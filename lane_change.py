from risk_engine.visual_overlay import draw_arrow

def detect_lane_change(frame, prev_center, curr_center):
    dx = curr_center[0] - prev_center[0]

    if abs(dx) > 60:
        draw_arrow(frame, prev_center, curr_center, "UNSAFE LANE CHANGE")
        return True
    return False
