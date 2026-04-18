def calculate_risk(payload: dict) -> dict:
    speed = payload.get("speed", 0)
    speed_limit = payload.get("speed_limit", 50)
    lane_changes = payload.get("lane_changes", 0)
    traffic = payload.get("traffic_density", "low")
    road = payload.get("road_condition", "good")

    risk_score = 0
    hazards = []

    # Speed risk
    speed_variance = max(0, speed - speed_limit)
    if speed_variance > 20:
        risk_score += 30
        hazards.append("overspeeding")

    # Lane change risk
    if lane_changes >= 3:
        risk_score += 25
        hazards.append("unsafe_lane_change")

    # Traffic risk
    if traffic == "high":
        risk_score += 20
        hazards.append("high_traffic")

    # Road risk
    if road in ["damaged", "pothole", "speed_breaker"]:
        risk_score += 25
        hazards.append("damaged_road")

    risk_detected = risk_score >= 40

    if risk_score >= 70:
        level = "HIGH"
    elif risk_score >= 40:
        level = "MEDIUM"
    else:
        level = "LOW"

    return {
        "timestamp": payload.get("timestamp"),
        "risk_detected": risk_detected,
        "risk_score": risk_score,
        "risk_level": level,
        "unsafe_lane_changes": lane_changes,
        "speed_variance": speed_variance,
        "road_hazards": hazards,
        "root_cause": " and ".join(hazards) if hazards else "Normal driving",
    }
