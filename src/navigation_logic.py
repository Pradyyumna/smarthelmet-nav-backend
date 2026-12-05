from typing import Dict, List


def get_navigation_cue(
    zone_depths: Dict[str, float],
    risk_score: int,
    trajectories: List[Dict],
    collision_flags: List[bool],
) -> Dict:
    left = float(zone_depths.get("left", 0.0))
    center = float(zone_depths.get("center", 0.0))
    right = float(zone_depths.get("right", 0.0))

    if any(collision_flags):
        return {"cue": "OBSTACLE AHEAD", "confidence": 95, "color": "#ef4444", "risk_score": risk_score}

    if risk_score > 80:
        return {"cue": "OBSTACLE AHEAD", "confidence": 90, "color": "#ef4444", "risk_score": risk_score}

    if center > 0.70:
        return {"cue": "SLOW DOWN", "confidence": 82, "color": "#fbbf24", "risk_score": risk_score}

    if center > 0.55 and left < right:
        return {"cue": "TURN LEFT", "confidence": 78, "color": "#38bdf8", "risk_score": risk_score}

    if center > 0.55 and right <= left:
        return {"cue": "TURN RIGHT", "confidence": 78, "color": "#38bdf8", "risk_score": risk_score}

    return {"cue": "GO STRAIGHT", "confidence": 88, "color": "#22c55e", "risk_score": risk_score}

