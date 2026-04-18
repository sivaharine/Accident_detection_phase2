from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")
db = client["accident_detection"]

# OLD COLLECTION (DO NOT TOUCH)
accident_logs = db["logs"]

# NEW COLLECTION (PHASE-2)
risk_logs = db["risk_logs"]
