"""FastAPI backend for Smart Face Attendance System (DeepFace + daily-deduplicated CSV)."""

import csv
import os
import re
import sys
import tempfile
from typing import Optional

from deepface import DeepFace
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from utils import ATTENDANCE_FILE, mark_attendance  # noqa: E402

FACES_DIR = os.path.join(BASE_DIR, "database", "faces")
SUPPORTED_EXTS = (".jpg", ".jpeg", ".png")
os.makedirs(FACES_DIR, exist_ok=True)

app = FastAPI(title="Smart Face Attendance API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "Smart Face Attendance API Running"}


@app.get("/health")
def health():
    users = [
        os.path.splitext(f)[0]
        for f in os.listdir(FACES_DIR)
        if f.lower().endswith(SUPPORTED_EXTS)
    ]
    return {"status": "ok", "registered_users": users}


@app.post("/enroll")
async def enroll(name: str = Form(...), file: UploadFile = File(...)):
    sanitized = re.sub(r"[^a-zA-Z0-9 _-]", "", name).strip().lower()
    if not sanitized:
        raise HTTPException(status_code=400, detail="Invalid name.")
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded image is empty.")
    dest = os.path.join(FACES_DIR, f"{sanitized}.jpg")
    with open(dest, "wb") as f:
        f.write(raw)
    return {"enrolled": sanitized, "path": dest}


@app.post("/verify")
async def verify(file: UploadFile = File(...)):
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded image is empty.")

    tmp_path: Optional[str] = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
            tmp.write(raw)
            tmp_path = tmp.name

        for fn in os.listdir(FACES_DIR):
            if not fn.lower().endswith(SUPPORTED_EXTS):
                continue
            ref_path = os.path.join(FACES_DIR, fn)
            try:
                res = DeepFace.verify(tmp_path, ref_path, enforce_detection=True)
            except ValueError:
                continue
            if res.get("verified"):
                person = os.path.splitext(fn)[0]
                newly_marked = mark_attendance(person, os.path.join(BASE_DIR, ATTENDANCE_FILE))
                return {
                    "matched": True,
                    "name": person,
                    "newly_marked": newly_marked,
                    "distance": res.get("distance"),
                }
        return {"matched": False, "name": None}
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


@app.get("/attendance")
def get_attendance():
    path = os.path.join(BASE_DIR, ATTENDANCE_FILE)
    if not os.path.exists(path):
        return {"records": []}
    rows = []
    with open(path, "r", newline="", encoding="utf-8") as f:
        for r in csv.reader(f):
            if len(r) >= 2:
                rows.append({"name": r[0], "timestamp": r[1]})
    return {"records": rows}
