import os
import time
from typing import Dict

import cv2
from flask import Flask, Response, jsonify, request
from flask_cors import CORS

from src.depth_estimator import DepthEstimator
from src.detector import DetectorConfig, ObjectDetector
from src.navigation_logic import get_navigation_cue
from src.risk_scorer import RiskScorer
from src.tracker import ObjectTracker
from src.utils import decode_base64_frame, encode_frame_to_base64, resize_frame
from src.visualizer import annotate_frame

print("[app.py] Initializing ML models...")
detector = ObjectDetector(DetectorConfig(confidence_threshold=float(os.getenv("MODEL_CONFIDENCE", "0.4"))))
depth_estimator = DepthEstimator()
risk_scorer = RiskScorer("models")
tracker = ObjectTracker()
print("[app.py] All models ready.")

app = Flask(__name__)
allowed_origins_env = os.getenv("ALLOWED_ORIGINS", "*").strip()
if allowed_origins_env == "*":
    CORS(app)
else:
    allowed_origins = [origin.strip() for origin in allowed_origins_env.split(",") if origin.strip()]
    CORS(app, resources={r"/*": {"origins": allowed_origins}})

_state: Dict[str, object] = {"webcam_active": False, "frame_idx": 0, "cached_depth": None}


def _run_pipeline(frame):
    frame = resize_frame(frame, 640, 480)

    detections = detector.detect(frame, use_tracking=True)
    tracker.update(detections)
    trajectories = tracker.get_trajectories(horizon_frames=10)

    _state["frame_idx"] = int(_state["frame_idx"]) + 1
    if _state["frame_idx"] % 2 == 1 or _state["cached_depth"] is None:
        _state["cached_depth"] = depth_estimator.estimate(frame)
    depth_map = _state["cached_depth"]
    zone_depths = depth_estimator.get_zone_depths(depth_map)

    persons = sum(1 for d in detections if d["category"] == "person")
    vehicles = sum(1 for d in detections if d["category"] == "vehicle")
    obstacles = sum(1 for d in detections if d["category"] == "obstacle")
    center_blocked = 1 if zone_depths["center"] > 0.6 else 0
    closest_obstacle_depth = zone_depths["center"] if detections else 0.0

    features = {
        "zone_depth_left": zone_depths["left"],
        "zone_depth_center": zone_depths["center"],
        "zone_depth_right": zone_depths["right"],
        "num_persons": persons,
        "num_vehicles": vehicles,
        "num_obstacles": obstacles,
        "closest_obstacle_depth": closest_obstacle_depth,
        "center_blocked": center_blocked,
    }
    risk_score = risk_scorer.score(features)

    frame_width = frame.shape[1]
    collision_flags = [tracker.is_on_collision_course(t["predicted"], frame_width) for t in trajectories]
    cue = get_navigation_cue(zone_depths, risk_score, trajectories, collision_flags)

    annotated = annotate_frame(frame, detections, depth_map, zone_depths, cue, trajectories)
    return {
        "cue": cue,
        "detections": detections,
        "zone_depths": zone_depths,
        "risk_score": risk_score,
        "trajectories": trajectories,
        "annotated": annotated,
    }


@app.get("/health")
def health():
    return jsonify({"status": "ok", "message": "Backend running"})


@app.get("/api/start_webcam")
def start_webcam():
    _state["webcam_active"] = True
    return jsonify({"status": "webcam started"})


@app.get("/api/stop_webcam")
def stop_webcam():
    _state["webcam_active"] = False
    return jsonify({"status": "webcam stopped"})


@app.post("/api/process_frame")
def process_frame():
    started = time.time()
    payload = request.get_json(silent=True) or {}
    frame_b64 = payload.get("frame")
    if not frame_b64:
        return jsonify({"error": "Missing 'frame'"}), 400

    try:
        frame = decode_base64_frame(frame_b64)
    except (ValueError, TypeError, OSError) as exc:
        return jsonify({"error": f"Invalid frame: {exc}"}), 400

    result = _run_pipeline(frame)
    cue = result["cue"]
    detections = result["detections"]
    zone_depths = result["zone_depths"]
    risk_score = result["risk_score"]
    trajectories = result["trajectories"]
    annotated = result["annotated"]
    annotated_b64 = encode_frame_to_base64(annotated, quality=80)

    elapsed_ms = round((time.time() - started) * 1000, 2)
    return jsonify(
        {
            "cue": cue,
            "detections": detections,
            "zone_depths": zone_depths,
            "risk_score": risk_score,
            "trajectories": [{"current": t["current"], "predicted": t["predicted"]} for t in trajectories],
            "annotated_frame": annotated_b64,
            "meta": {"pipeline_ms": elapsed_ms},
        }
    )


@app.get("/api/video_stream")
def video_stream():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        cap = cv2.VideoCapture(1)
    if not cap.isOpened():
        return jsonify({"error": "Webcam not available"}), 503

    def generate():

        try:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                result = _run_pipeline(frame)
                annotated = result["annotated"]
                ok_jpg, jpeg = cv2.imencode(".jpg", annotated, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
                if not ok_jpg:
                    continue
                payload = jpeg.tobytes()
                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n" + payload + b"\r\n"
                )
        finally:
            cap.release()

    return Response(generate(), mimetype="multipart/x-mixed-replace; boundary=frame")


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)

