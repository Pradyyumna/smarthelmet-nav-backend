import base64
from io import BytesIO
from typing import Dict, Tuple

import cv2
import numpy as np
from PIL import Image


def resize_frame(frame: np.ndarray, width: int = 640, height: int = 480) -> np.ndarray:
    return cv2.resize(frame, (width, height), interpolation=cv2.INTER_LINEAR)


def decode_base64_frame(frame_b64: str) -> np.ndarray:
    if "," in frame_b64:
        frame_b64 = frame_b64.split(",", 1)[1]
    raw = base64.b64decode(frame_b64)
    np_arr = np.frombuffer(raw, np.uint8)
    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if frame is None:
        raise ValueError("Unable to decode frame data")
    return frame


def encode_frame_to_base64(frame: np.ndarray, quality: int = 80) -> str:
    ok, encoded = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    if not ok:
        raise ValueError("Unable to encode frame")
    return "data:image/jpeg;base64," + base64.b64encode(encoded.tobytes()).decode("utf-8")


def pil_to_numpy_rgb(image: Image.Image) -> np.ndarray:
    return np.array(image.convert("RGB"))


def get_frame_zone(frame_width: int, x_value: int) -> str:
    left_end = frame_width // 3
    center_end = (frame_width * 2) // 3
    if x_value < left_end:
        return "left"
    if x_value < center_end:
        return "center"
    return "right"


def split_depth_zones(depth_map: np.ndarray) -> Dict[str, float]:
    h, w = depth_map.shape
    one_third = w // 3
    left = float(np.mean(depth_map[:, :one_third]))
    center = float(np.mean(depth_map[:, one_third : 2 * one_third]))
    right = float(np.mean(depth_map[:, 2 * one_third :]))
    return {"left": left, "center": center, "right": right}


def normalize_01(array: np.ndarray) -> np.ndarray:
    mn = float(array.min())
    mx = float(array.max())
    if mx - mn < 1e-8:
        return np.zeros_like(array, dtype=np.float32)
    return ((array - mn) / (mx - mn)).astype(np.float32)


def depth_to_color(depth_map: np.ndarray) -> np.ndarray:
    depth_u8 = (np.clip(depth_map, 0.0, 1.0) * 255).astype(np.uint8)
    return cv2.applyColorMap(depth_u8, cv2.COLORMAP_TURBO)


def blank_frame(width: int = 640, height: int = 480) -> np.ndarray:
    return np.zeros((height, width, 3), dtype=np.uint8)

