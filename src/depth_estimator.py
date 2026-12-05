from typing import Dict, Optional

import cv2
import numpy as np

from .utils import normalize_01, split_depth_zones

try:
    import torch
except ImportError:
    torch = None


class DepthEstimator:
    def __init__(self):
        self.device = "cpu"
        self.model = None
        self.transform = None
        if torch is None:
            print("[depth] torch unavailable; depth estimator using grayscale fallback.")
            return

        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = torch.hub.load("intel-isl/MiDaS", "MiDaS_small", trust_repo=True)
        transforms = torch.hub.load("intel-isl/MiDaS", "transforms", trust_repo=True)
        self.transform = transforms.small_transform
        self.model.to(self.device)
        self.model.eval()
        print(f"[depth] MiDaS_small loaded on {self.device}.")

    def estimate(self, frame: np.ndarray) -> np.ndarray:
        if self.model is None or self.transform is None or torch is None:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32)
            return normalize_01(gray)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        input_batch = self.transform(rgb).to(self.device)
        with torch.no_grad():
            prediction = self.model(input_batch)
            prediction = torch.nn.functional.interpolate(
                prediction.unsqueeze(1),
                size=rgb.shape[:2],
                mode="bicubic",
                align_corners=False,
            ).squeeze()
            depth_map = prediction.cpu().numpy()
        return normalize_01(depth_map.astype(np.float32))

    def get_zone_depths(self, depth_map: np.ndarray) -> Dict[str, float]:
        return split_depth_zones(depth_map)

