from pathlib import Path
from typing import Dict, List

import numpy as np

try:
    import torch
    import torch.nn as nn
except ImportError:
    torch = None
    nn = None


FEATURE_ORDER = [
    "zone_depth_left",
    "zone_depth_center",
    "zone_depth_right",
    "num_persons",
    "num_vehicles",
    "num_obstacles",
    "closest_obstacle_depth",
    "center_blocked",
]


class MLP(nn.Module if nn is not None else object):
    def __init__(self):
        if nn is None:
            return
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(8, 32),
            nn.ReLU(),
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Linear(16, 1),
            nn.Sigmoid(),
        )

    def forward(self, x):
        return self.net(x)


class RiskScorer:
    def __init__(self, model_dir: str = "models"):
        self.model_dir = Path(model_dir)
        self.model = None
        self.scaler_mean = np.zeros((8,), dtype=np.float32)
        self.scaler_std = np.ones((8,), dtype=np.float32)

        scaler_path = self.model_dir / "risk_scaler.npz"
        if scaler_path.exists():
            data = np.load(scaler_path)
            self.scaler_mean = data["mean"].astype(np.float32)
            self.scaler_std = np.clip(data["std"].astype(np.float32), 1e-6, None)

        if torch is None or nn is None:
            print("[risk] torch unavailable; using heuristic scorer.")
            return

        model_path = self.model_dir / "risk_scorer.pth"
        if not model_path.exists():
            print("[risk] models/risk_scorer.pth not found; using heuristic scorer.")
            return

        self.model = MLP()
        state_dict = torch.load(model_path, map_location="cpu")
        self.model.load_state_dict(state_dict)
        self.model.eval()
        print("[risk] Loaded trained MLP model.")

    def _vectorize(self, features_dict: Dict[str, float]) -> np.ndarray:
        return np.array([float(features_dict.get(k, 0.0)) for k in FEATURE_ORDER], dtype=np.float32)

    def _heuristic_score(self, f: Dict[str, float]) -> int:
        center = float(f.get("zone_depth_center", 0.0))
        left = float(f.get("zone_depth_left", 0.0))
        right = float(f.get("zone_depth_right", 0.0))
        persons = float(f.get("num_persons", 0))
        vehicles = float(f.get("num_vehicles", 0))
        obstacles = float(f.get("num_obstacles", 0))
        closest = float(f.get("closest_obstacle_depth", 0.0))
        center_blocked = float(f.get("center_blocked", 0))

        score = (
            center * 45
            + max(left, right) * 10
            + persons * 4
            + vehicles * 9
            + obstacles * 7
            + closest * 20
            + center_blocked * 12
        )
        return int(max(0, min(100, round(score))))

    def score(self, features_dict: Dict[str, float]) -> int:
        if self.model is None or torch is None:
            return self._heuristic_score(features_dict)

        vector = self._vectorize(features_dict)
        normalized = (vector - self.scaler_mean) / self.scaler_std
        x = torch.tensor(normalized.reshape(1, -1), dtype=torch.float32)
        with torch.no_grad():
            y = self.model(x).item()
        return int(max(0, min(100, round(y * 100))))

