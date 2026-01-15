from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime
import uuid
import os
import shutil
import sys
import json

import sys

print("🚀 Starting FastAPI application...")

# ---------------------------
# CONFIG
# ---------------------------

BASE_URL = "http://localhost:8000"  # change after deployment
UPLOAD_DIR = "uploads"

print("📁 Upload directory set to:", UPLOAD_DIR)

# ---------------------------
# FIREBASE INITIALIZATION
# ---------------------------

try:
    firebase_creds = os.getenv("FIREBASE_CREDENTIALS")

    if firebase_creds:
        # Used on Render (production)
        cred = credentials.Certificate(json.loads(firebase_creds))
        print("🔐 Firebase credentials loaded from environment variable")
    else:
        # Used locally (development)
        cred = credentials.Certificate("firebase-credentials.json")
        print("📁 Firebase credentials loaded from local file")

    firebase_admin.initialize_app(cred)
    print("✅ Firebase initialized successfully")

except Exception as e:
    print("❌ Firebase initialization FAILED")
    print("ERROR:", e)
    sys.exit(1)

# ---------------------------
# FASTAPI APP
# ---------------------------

app = FastAPI()
print("⚡ FastAPI app created")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

print("🌍 CORS middleware enabled")

# ---------------------------
# STATIC FILES (IMAGES)
# ---------------------------

try:
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    print("📂 Upload directory ready")
except Exception as e:
    print("❌ Failed to create upload directory")
    print("ERROR:", e)
    sys.exit(1)

app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
print("🖼️ Static files mounted at /uploads")

# ---------------------------
# API: SAVE MEMORY
# ---------------------------

@app.post("/memory")
async def save_memory(
    title: str = Form(...),
    description: str = Form(...),
    caption: str = Form(...),
    mood: str = Form(None),
    image: UploadFile = File(...)
):
    print("\n➡️ /memory API CALLED")

    print("📌 Received Data:")
    print("   Title:", title)
    print("   Description:", description)
    print("   Caption:", caption)
    print("   Mood:", mood)
    print("   Image Filename:", image.filename)

    try:
        filename = f"{uuid.uuid4()}-{image.filename}"
        filepath = os.path.join(UPLOAD_DIR, filename)

        print("💾 Saving image to:", filepath)

        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)

        print("✅ Image saved locally")

    except Exception as e:
        print("❌ Image saving FAILED")
        print("ERROR:", e)
        return {"error": "Image upload failed"}

    image_url = f"{BASE_URL}/uploads/{filename}"
    print("🔗 Image URL generated:", image_url)

    memory_data = {
        "title": title,
        "description": description,
        "caption": caption,
        "mood": mood,
        "imageUrl": image_url,
        "createdAt": datetime.utcnow()
    }

    print("🗂️ Data to be stored in Firestore:")
    print(memory_data)

    try:
        db.collection("memories").add(memory_data)
        print("✅ Firestore write SUCCESS")
    except Exception as e:
        print("❌ Firestore write FAILED")
        print("ERROR:", e)
        return {"error": "Firestore write failed"}

    return {
        "message": "Memory saved successfully",
        "imageUrl": image_url
    }

# ---------------------------
# API: FETCH MEMORIES
# ---------------------------

@app.get("/memories")
def get_memories():
    print("\n➡️ /memories API CALLED")

    try:
        docs = (
            db.collection("memories")
            .order_by("createdAt", direction=firestore.Query.DESCENDING)
            .stream()
        )

        memories = []
        for doc in docs:
            data = doc.to_dict()
            data["id"] = doc.id
            memories.append(data)

        print(f"📦 Retrieved {len(memories)} memories")
        return memories

    except Exception as e:
        print("❌ Failed to fetch memories")
        print("ERROR:", e)
        return {"error": "Failed to fetch memories"}
