from risk_engine.visual_overlay import draw_box

def detect_overspeed(frame, box, speed, avg_speed):
    if speed > avg_speed + 15:
        draw_box(frame, box, f"OVERSPEED {int(speed)} km/h", (0,165,255))
        return True
    return False
