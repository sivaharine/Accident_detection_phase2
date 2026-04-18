import cv2, os
from datetime import datetime

def save_risk_frame(frame, risk_type):
    os.makedirs(f"risk_images/{risk_type}", exist_ok=True)
    filename = f"{risk_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    path = f"risk_images/{risk_type}/{filename}"
    cv2.imwrite(path, frame)
    return path
