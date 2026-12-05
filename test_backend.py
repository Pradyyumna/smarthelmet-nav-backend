import base64
import sys
from typing import Tuple

import cv2
import numpy as np

from app import app


def _dummy_frame() -> str:
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    ok, encoded = cv2.imencode(".jpg", frame)
    if not ok:
        raise RuntimeError("Failed to create test frame")
    return "data:image/jpeg;base64," + base64.b64encode(encoded.tobytes()).decode("utf-8")


def run() -> int:
    client = app.test_client()
    checks = []

    health = client.get("/health")
    checks.append(("GET /health", health.status_code == 200 and health.json.get("status") == "ok"))

    frame_payload = {"frame": _dummy_frame()}
    processed = client.post("/api/process_frame", json=frame_payload)
    p_json = processed.json or {}
    checks.append(("POST /api/process_frame status", processed.status_code == 200))
    checks.append(("POST /api/process_frame cue", "cue" in p_json))
    checks.append(("POST /api/process_frame detections", isinstance(p_json.get("detections"), list)))
    checks.append(("POST /api/process_frame risk_score", isinstance(p_json.get("risk_score"), int)))
    checks.append(
        (
            "POST /api/process_frame annotated_frame",
            str(p_json.get("annotated_frame", "")).startswith("data:image"),
        )
    )

    start_webcam = client.get("/api/start_webcam")
    checks.append(("GET /api/start_webcam", start_webcam.status_code == 200 and "started" in start_webcam.json.get("status", "")))

    stop_webcam = client.get("/api/stop_webcam")
    checks.append(("GET /api/stop_webcam", stop_webcam.status_code == 200 and "stopped" in stop_webcam.json.get("status", "")))

    stream = client.get("/api/video_stream")
    stream_ok = stream.status_code in (200, 503)
    checks.append(("GET /api/video_stream", stream_ok))

    bad = client.post("/api/process_frame", json={"frame": "not_base64"})
    checks.append(("POST /api/process_frame corrupt", bad.status_code == 400 and "error" in (bad.json or {})))

    failed = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print(f"{name}: {'PASS' if ok else 'FAIL'}")

    if failed:
        print("Failed checks:", ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(run())

