from fastapi import APIRouter
from risk_engine.risk_score import calculate_risk
from database import risk_logs
from pymongo import MongoClient
from datetime import datetime
from bson import ObjectId

client = MongoClient("mongodb://localhost:27017")
db = client["accident_detection"]
accident_logs = db["logs"]

router = APIRouter(prefix="/risk", tags=["Risk Analysis"])

@router.post("/analyze")
def analyze_risk(payload: dict):
    payload["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    result = calculate_risk(payload)

    if result["risk_detected"]:
        risk_logs.insert_one(result)

    # ✅ VERY IMPORTANT FIX
    result.pop("_id", None)

    return result


@router.get("/events")
def get_risk_events():
    # Get all risk events and enrich with accident image/video data
    risk_records = list(risk_logs.find({}, {"_id": 0}))
    print(f"Total risk records in DB: {len(risk_records)}")
    
    # Try to match with accident logs by timestamp
    enriched_records = []
    for risk in risk_records:
        enriched = dict(risk)
        
        # Try to find matching accident log by timestamp (match date portion)
        timestamp_date = risk.get("timestamp", "")[:10]  # Get YYYY-MM-DD part
        print(f"Looking for accident with date: {timestamp_date}")
        
        accident = accident_logs.find_one(
            {"timestamp": {"$regex": f"^{timestamp_date}"}},
            {"_id": 0}
        )
        
        if accident:
            print(f"Found matching accident: {accident}")
            enriched["image_path"] = accident.get("image_path", "")
            enriched["video_path"] = accident.get("video_path", "")
            enriched["vehicle_type"] = accident.get("vehicle_type", "")
        else:
            print(f"No matching accident found for date {timestamp_date}")
        
        # Include all risk events (with or without images)
        enriched_records.append(enriched)
    
    print(f"Returning {len(enriched_records)} enriched records")
    return enriched_records

