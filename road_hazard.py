import cv2
from risk_engine.visual_overlay import draw_contour

def detect_road_damage(frame, contours):
    detected = False
    for cnt in contours:
        if cv2.contourArea(cnt) > 500:
            draw_contour(frame, cnt, "ROAD DAMAGE")
            detected = True
    return detected
