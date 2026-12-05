from collections import defaultdict
from typing import Dict, List, Tuple

import numpy as np


class ObjectTracker:
    def __init__(self):
        self.track_history: Dict[int, List[Tuple[int, int, int]]] = defaultdict(list)
        self.last_seen: Dict[int, int] = {}
        self.frame_number = 0

    def update(self, detections: List[Dict]) -> None:
        self.frame_number += 1
        for det in detections:
            track_id = det.get("id")
            if track_id is None:
                continue
            self.track_history[track_id].append((int(det["cx"]), int(det["cy"]), self.frame_number))
            self.track_history[track_id] = self.track_history[track_id][-5:]
            self.last_seen[track_id] = self.frame_number

        stale_ids = [tid for tid, seen in self.last_seen.items() if self.frame_number - seen > 10]
        for tid in stale_ids:
            self.track_history.pop(tid, None)
            self.last_seen.pop(tid, None)

    def get_trajectories(self, horizon_frames: int = 10) -> List[Dict]:
        trajectories: List[Dict] = []
        for track_id, points in self.track_history.items():
            if len(points) < 2:
                continue
            coords = np.array([[p[0], p[1]] for p in points], dtype=np.float32)
            deltas = np.diff(coords, axis=0)
            velocity = np.mean(deltas[-3:], axis=0) if len(deltas) >= 3 else np.mean(deltas, axis=0)
            current = coords[-1]
            predicted = current + velocity * horizon_frames
            trajectories.append(
                {
                    "id": track_id,
                    "current": [int(current[0]), int(current[1])],
                    "predicted": [int(predicted[0]), int(predicted[1])],
                }
            )
        return trajectories

    @staticmethod
    def is_on_collision_course(predicted_pos: List[int], frame_width: int) -> bool:
        x = predicted_pos[0]
        center_start = frame_width // 3
        center_end = (frame_width * 2) // 3
        return center_start <= x < center_end

