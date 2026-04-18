import cv2

def detect_congestion(frame, vehicle_count):
    if vehicle_count > 10:
        overlay = frame.copy()
        cv2.rectangle(
            overlay,
            (0,0),
            (frame.shape[1], frame.shape[0]),
            (255,0,0),
            -1
        )
        cv2.addWeighted(overlay, 0.15, frame, 0.85, 0, frame)
        cv2.putText(frame, f"HIGH TRAFFIC: {vehicle_count}",
                    (20,40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (255,255,255),
                    2)
        return True
    return False
