from typing import Dict, List

import cv2
import numpy as np

from .utils import depth_to_color


CATEGORY_COLORS = {
    "person": (56, 189, 248),
    "vehicle": (34, 197, 94),
    "obstacle": (251, 146, 60),
}


def _draw_detections(frame: np.ndarray, detections: List[Dict]) -> None:
    for d in detections:
        x1, y1, x2, y2 = d["box"]
        color = CATEGORY_COLORS.get(d.get("category", "obstacle"), (255, 255, 255))
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        text = f"{d['label']} {d['confidence']:.2f}"
        cv2.putText(frame, text, (x1, max(20, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2, cv2.LINE_AA)


def _draw_cue(frame: np.ndarray, cue: Dict) -> None:
    cv2.rectangle(frame, (10, 10), (330, 70), (18, 24, 38), -1)
    text = f"{cue['cue']} ({cue['risk_score']})"
    cv2.putText(frame, text, (20, 48), cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)


def _draw_depth_bars(frame: np.ndarray, zone_depths: Dict[str, float]) -> None:
    h, w = frame.shape[:2]
    x = 12
    y = h - 90
    for name in ["left", "center", "right"]:
        v = float(zone_depths.get(name, 0.0))
        cv2.putText(frame, f"{name}: {v:.2f}", (x, y - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (230, 230, 230), 1)
        cv2.rectangle(frame, (x, y), (x + 100, y + 12), (50, 50, 50), -1)
        cv2.rectangle(frame, (x, y), (x + int(100 * min(max(v, 0.0), 1.0)), y + 12), (14, 165, 233), -1)
        x += 112


def _draw_trajectories(frame: np.ndarray, trajectories: List[Dict]) -> None:
    for t in trajectories:
        c = tuple(t["current"])
        p = tuple(t["predicted"])
        cv2.circle(frame, c, 4, (255, 255, 0), -1)
        cv2.line(frame, c, p, (255, 255, 0), 2, cv2.LINE_AA)


def annotate_frame(
    frame: np.ndarray,
    detections: List[Dict],
    depth_map: np.ndarray,
    zone_depths: Dict[str, float],
    cue: Dict,
    trajectories: List[Dict],
) -> np.ndarray:
    out = frame.copy()
    _draw_detections(out, detections)
    heatmap = depth_to_color(depth_map)
    out = cv2.addWeighted(out, 0.7, heatmap, 0.3, 0)
    _draw_cue(out, cue)
    _draw_depth_bars(out, zone_depths)
    _draw_trajectories(out, trajectories)
    return out

