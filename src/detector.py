from dataclasses import dataclass
import importlib.util
from typing import Dict, List, Optional

import numpy as np

try:
    from ultralytics import YOLO
except ImportError:
    YOLO = None


@dataclass
class DetectorConfig:
    model_name: str = "yolov8n.pt"
    confidence_threshold: float = 0.4


class ObjectDetector:
    def __init__(self, config: Optional[DetectorConfig] = None):
        self.config = config or DetectorConfig()
        self.model = None
        self.tracking_available = importlib.util.find_spec("lap") is not None
        if YOLO is None:
            print("[detector] ultralytics unavailable; detector disabled.")
            return
        self.model = YOLO(self.config.model_name)
        print("[detector] YOLO loaded:", self.config.model_name)
        if not self.tracking_available:
            print("[detector] 'lap' not installed; ByteTrack disabled.")

    @staticmethod
    def _category_from_label(label: str) -> str:
        if label in {"person", "bicycle", "motorcycle"}:
            return "person"
        if label in {"car", "truck", "bus"}:
            return "vehicle"
        return "obstacle"

    def _result_to_detections(self, result) -> List[Dict]:
        detections: List[Dict] = []
        names = result.names
        boxes = result.boxes
        if boxes is None:
            return detections

        xyxy = boxes.xyxy.cpu().numpy() if boxes.xyxy is not None else np.empty((0, 4))
        conf = boxes.conf.cpu().numpy() if boxes.conf is not None else np.empty((0,))
        cls = boxes.cls.cpu().numpy() if boxes.cls is not None else np.empty((0,))
        ids = boxes.id.cpu().numpy().astype(int) if getattr(boxes, "id", None) is not None else None

        for idx, box in enumerate(xyxy):
            score = float(conf[idx])
            if score < self.config.confidence_threshold:
                continue
            class_id = int(cls[idx])
            label = names[class_id]
            x1, y1, x2, y2 = [int(v) for v in box.tolist()]
            cx = int((x1 + x2) / 2)
            cy = int((y1 + y2) / 2)
            item = {
                "label": label,
                "confidence": round(score, 4),
                "box": [x1, y1, x2, y2],
                "cx": cx,
                "cy": cy,
                "category": self._category_from_label(label),
            }
            if ids is not None and idx < len(ids):
                item["id"] = int(ids[idx])
            detections.append(item)
        return detections

    def detect(self, frame: np.ndarray, use_tracking: bool = True) -> List[Dict]:
        if self.model is None:
            return []
        if use_tracking and self.tracking_available:
            try:
                results = self.model.track(frame, persist=True, verbose=False)
            except ModuleNotFoundError as exc:
                if exc.name != "lap":
                    raise
                print("[detector] 'lap' missing for ByteTrack; falling back to detect-only mode.")
                self.tracking_available = False
                results = self.model(frame, verbose=False)
        else:
            results = self.model(frame, verbose=False)
        if not results:
            return []
        return self._result_to_detections(results[0])

