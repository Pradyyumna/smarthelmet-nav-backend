import time

import cv2

from src.depth_estimator import DepthEstimator
from src.detector import ObjectDetector
from src.navigation_logic import get_navigation_cue
from src.risk_scorer import RiskScorer
from src.tracker import ObjectTracker
from src.utils import resize_frame
from src.visualizer import annotate_frame


def main():
    detector = ObjectDetector()
    depth_estimator = DepthEstimator()
    risk_scorer = RiskScorer("models")
    tracker = ObjectTracker()

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        cap = cv2.VideoCapture(1)
    if not cap.isOpened():
        raise RuntimeError("Webcam not available")

    last_print = time.time()
    frame_idx = 0
    cached_depth = None

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = resize_frame(frame)

        detections = detector.detect(frame, use_tracking=True)
        tracker.update(detections)
        trajectories = tracker.get_trajectories(10)

        frame_idx += 1
        if frame_idx % 2 == 1 or cached_depth is None:
            cached_depth = depth_estimator.estimate(frame)
        depth_map = cached_depth
        zone_depths = depth_estimator.get_zone_depths(depth_map)

        features = {
            "zone_depth_left": zone_depths["left"],
            "zone_depth_center": zone_depths["center"],
            "zone_depth_right": zone_depths["right"],
            "num_persons": sum(1 for d in detections if d["category"] == "person"),
            "num_vehicles": sum(1 for d in detections if d["category"] == "vehicle"),
            "num_obstacles": sum(1 for d in detections if d["category"] == "obstacle"),
            "closest_obstacle_depth": zone_depths["center"] if detections else 0.0,
            "center_blocked": 1 if zone_depths["center"] > 0.6 else 0,
        }
        risk_score = risk_scorer.score(features)
        collision_flags = [tracker.is_on_collision_course(t["predicted"], frame.shape[1]) for t in trajectories]
        cue = get_navigation_cue(zone_depths, risk_score, trajectories, collision_flags)

        annotated = annotate_frame(frame, detections, depth_map, zone_depths, cue, trajectories)
        cv2.imshow("SmartHelmet Demo", annotated)

        if time.time() - last_print > 1.0:
            print(f"Cue: {cue['cue']} | Risk: {risk_score} | Detections: {len(detections)}")
            last_print = time.time()

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()

