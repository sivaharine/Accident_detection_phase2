import os
import cv2
import tempfile
import collections
import base64
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from pymongo import MongoClient
from twilio.rest import Client

# ✅ NEW GEMINI SDK
import google.generativeai as genai

# ================= PHASE-2 IMPORTS =================
from risk_api import router as risk_router
from risk_engine.risk_score import calculate_risk
from database import risk_logs

# ================= FASTAPI APP =================
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= FOLDERS =================
BASE_DIR = os.path.dirname(__file__)
IMAGES_DIR = os.path.join(BASE_DIR, "images")
VIDEOS_DIR = os.path.join(BASE_DIR, "videos")

os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(VIDEOS_DIR, exist_ok=True)

# ================= DATABASE =================
client = MongoClient("mongodb://localhost:27017")
db = client["accident_detection"]
accident_logs = db["logs"]

# ================= GEMINI CLIENT =================
genai.configure(api_key="AIzaSyB1_131vJyBHciF530hEBAiGR6mNcFu1NY")

def gemini_generate(image: Image, prompt: str) -> str:
    """Unified Gemini call (NEW SDK – SAFE)"""
    try:
        model = genai.GenerativeModel("gemini-2.5-flash")
        response = model.generate_content([image, prompt])
        return response.text or ""
    except Exception as e:
        print(f"Gemini error: {e}")
        return ""

# ================= TWILIO (OPTIONAL) =================
try:
    tClient = Client("SID", "TOKEN")
except Exception:
    tClient = None

# ================= GLOBALS =================
frame_buffer = collections.deque(maxlen=120)
VALID_VEHICLE_TYPES = ["car", "truck", "bus", "bike", "auto", "other"]

# ================= UTILS =================
def extract_frames(video_path, frame_interval=240):
    cap = cv2.VideoCapture(video_path)
    frames = []
    count = 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame_buffer.append(frame)

        if count % frame_interval == 0:
            pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            frames.append((pil, frame))

        count += 1

    cap.release()
    return frames


def save_video(frames, output_path, fps=30):
    if not frames:
        return None

    h, w, _ = frames[0].shape
    out = cv2.VideoWriter(
        output_path,
        cv2.VideoWriter_fourcc(*"avc1"),
        fps,
        (w, h),
    )

    for f in frames:
        out.write(f)

    out.release()
    return output_path if os.path.exists(output_path) else None


def frame_to_base64(frame):
    _, buf = cv2.imencode(".jpg", frame)
    return base64.b64encode(buf).decode()


def analyze_accident(image: Image) -> bool:
    try:
        text = gemini_generate(
            image,
            "Is there an accident? Reply only True or False."
        )
        return "true" in text.lower()
    except Exception as e:
        print("Gemini accident error:", e)
        return False


def detect_vehicle(image: Image) -> str:
    try:
        text = gemini_generate(
            image,
            "Vehicle type? Choose: car, truck, bus, bike, auto, other."
        ).lower()

        for v in VALID_VEHICLE_TYPES:
            if v in text:
                return v
    except Exception as e:
        print("Gemini vehicle error:", e)

    return "other"

# ================= INCLUDE RISK ROUTER =================
app.include_router(risk_router)

# ================= ACCIDENT + RISK UPLOAD =================
@app.post("/upload/")
async def upload_video(
    file: UploadFile = File(...),
    vehicle_type: Optional[str] = Form(None),
):
    frame_buffer.clear()

    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
        tmp.write(await file.read())
        video_path = tmp.name

    frames = extract_frames(video_path)
    os.remove(video_path)

    for pil_img, cv_img in frames:
        if analyze_accident(pil_img):
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")

            img_name = f"accident_frame_{ts}.jpg"
            vid_name = f"accident_clip_{ts}.mp4"

            img_path = os.path.join(IMAGES_DIR, img_name)
            vid_path = os.path.join(VIDEOS_DIR, vid_name)

            cv2.imwrite(img_path, cv_img)
            save_video(list(frame_buffer), vid_path)

            if not vehicle_type:
                vehicle_type = detect_vehicle(pil_img)

            accident_logs.insert_one({
                "timestamp": datetime.now(),
                "image_path": img_path,
                "video_path": vid_path,
                "vehicle_type": vehicle_type,
            })

            # ================= AUTO RISK ANALYSIS =================
            risk_payload = {
                "speed": 85,
                "speed_limit": 50,
                "lane_changes": 3,
                "traffic_density": "high",
                "road_condition": "damaged",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }

            risk_result = calculate_risk(risk_payload)
            if risk_result["risk_detected"]:
                # Add image and video paths to risk result
                risk_result["image_path"] = f"/accident_frame/{img_name}"
                risk_result["video_path"] = f"/accident_video/{vid_name}"
                risk_result["vehicle_type"] = vehicle_type
                risk_logs.insert_one(risk_result)
                # Convert ObjectId to string for JSON serialization
                risk_result_serialized = {**risk_result, "_id": str(risk_result.get("_id", ""))}
            else:
                risk_result_serialized = risk_result

            return {
                "accident_detected": True,
                "video_path": f"/accident_video/{vid_name}",
                "frame_path": f"/accident_frame/{img_name}",
                "frame_base64": frame_to_base64(cv_img),
                "vehicle_type": vehicle_type,
                "risk": risk_result_serialized,
            }

    return {"accident_detected": False}

# ================= FILE SERVING =================
@app.get("/accident_frame/{filename}")
def get_frame(filename: str):
    path = os.path.join(IMAGES_DIR, filename)
    if not os.path.exists(path):
        return JSONResponse({"error": "Image not found"}, status_code=404)
    return FileResponse(path, media_type="image/jpeg")


@app.get("/accident_video/{filename}")
def get_video(filename: str):
    path = os.path.join(VIDEOS_DIR, filename)
    if not os.path.exists(path):
        return JSONResponse({"error": "Video not found"}, status_code=404)
    return FileResponse(path, media_type="video/mp4")


@app.get("/accident_images/")
def get_images():
    records = accident_logs.find({}, {"_id": 0})
    return {
        "images": [
            {
                "timestamp": r["timestamp"].strftime("%Y-%m-%d %H:%M:%S"),
                "image_path": f"/accident_frame/{os.path.basename(r['image_path'])}",
                "vehicle_type": r["vehicle_type"],
            }
            for r in records
        ]
    }


@app.get("/accident_videos/")
def get_videos():
    records = accident_logs.find({}, {"_id": 0})
    return {
        "videos": [
            {
                "timestamp": r["timestamp"].strftime("%Y-%m-%d %H:%M:%S"),
                "video_path": f"/accident_video/{os.path.basename(r['video_path'])}",
                "image_path": f"/accident_frame/{os.path.basename(r['image_path'])}",
                "vehicle_type": r["vehicle_type"],
            }
            for r in records
        ]
    }


@app.get("/vehicle_types/")
def vehicle_types():
    pipeline = [
        {"$group": {"_id": "$vehicle_type", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    data = list(accident_logs.aggregate(pipeline))
    return {"vehicle_stats": [{"vehicle_type": d["_id"], "count": d["count"]} for d in data]}
