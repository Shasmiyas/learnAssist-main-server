from dotenv import load_dotenv
load_dotenv()

import httpx
from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel
from datetime import datetime
import secrets
import re

from fastapi import BackgroundTasks
from google.cloud.firestore import SERVER_TIMESTAMP
from db.firestore import db
from services.class_service import *


AI_SERVER = "http://localhost:8003/generate-notes-dummy"

router = APIRouter()

STT_SERVER_IP = "localhost:8001"
http_client = httpx.AsyncClient()


# ============================
# REQUEST MODELS
# ============================


class StartSessionRequest(BaseModel):
    classId: str
    subject: str
    overrideReason: str | None = None


class EndSessionRequest(BaseModel):
    sessionId: str


# ============================
# START SESSION
# ============================


@router.post("/start")
async def start_session(
    data: StartSessionRequest,
    request: Request,
):
    token_user = request.state.user
    teacher_uid = token_user["uid"]

    # 🔍 Load user profile
    user_doc = db.collection("users").document(teacher_uid).get()

    if not user_doc.exists:
        raise HTTPException(status_code=403, detail="User profile not found")

    user = user_doc.to_dict()

    if user.get("role") != "teacher":
        raise HTTPException(status_code=403, detail="Only teachers can start sessions")

    # 🔐 Generate cryptographically secure session ID
    session_id = secrets.token_urlsafe(16)
    print(data)

    class_exists = is_class_exists(data.classId)

    if not class_exists:
        raise HTTPException(status_code=404, detail="Class not found")

    # 🧠 Check regular teacher list (soft rule)
    regular_teachers = get_teachers_for_class_service(data.classId)
    is_override = teacher_uid not in regular_teachers
    print("SESSION START: ", session_id)
    print(data.classId)
    try:
        stt_response = await http_client.post(
            f"http://{STT_SERVER_IP}/recognizer/start",
            json={
                "session_id": session_id,
                "class_id": data.classId,
                "grammar": None,
            },
        )
        stt_response.raise_for_status()
        stt_data = stt_response.json()
        audio_capability = stt_data["audio_capability"]

    except Exception as e:
        print("STT ERROR1:", str(e))  # prints full error in terminal
        raise HTTPException(status_code=500, detail=str(e))

    # ✍️ Write session
    session_doc = {
        "sessionId": session_id,
        "classId": data.classId,
        "teacherUid": teacher_uid,
        "subject": data.subject,
        "status": "active",
        "override": is_override,
        "overrideReason": data.overrideReason if is_override else None,
        "createdAt": SERVER_TIMESTAMP,
        "startedAt": SERVER_TIMESTAMP,
        "endedAt": None,
        "joinedStudents": [],
        "audioCapability": audio_capability,
    }

    db.collection("sessions").document(session_id).set(session_doc)

    return {
        "sessionId": session_id,
        "override": is_override,
        "audioCapability": audio_capability,
    }


# ============================
# END SESSION
# ============================


@router.post("/end")
async def end_session(
    data: EndSessionRequest,
    request: Request,
    background_tasks: BackgroundTasks,
):

    token_user = request.state.user
    teacher_uid = token_user["uid"]
    print(teacher_uid)
    user_doc = db.collection("users").document(teacher_uid).get()
    if not user_doc.exists:
        raise HTTPException(status_code=403, detail="User profile not found")

    user = user_doc.to_dict()

    if user.get("role") != "teacher":
        raise HTTPException(status_code=403, detail="Only teachers can end sessions")

    session_ref = db.collection("sessions").document(data.sessionId)
    session_doc = session_ref.get()

    if not session_doc.exists:
        raise HTTPException(status_code=404, detail="Session not found")

    session = session_doc.to_dict()

    if session["teacherUid"] != teacher_uid:
        raise HTTPException(status_code=403, detail="Not session owner")

    if session["status"] == "ended":
        return {"status": "already_ended"}

    try:
        await http_client.post(
            f"http://{STT_SERVER_IP}/recognizer/end",
            json={"session_id": data.sessionId},
        )
    except Exception:
        pass  # don't block ending session if STT fails

    session_ref.update(
        {
            "status": "ended",
            "endedAt": SERVER_TIMESTAMP,
        }
    )

    background_tasks.add_task(process_transcript, data.sessionId)

    return {"status": "ended"}


async def process_transcript(session_id: str):
    try:
        print("Transcript processing started")

        # 1️⃣ Fetch raw transcript chunks from Postgres
        from db.DBFunction import get_full_transcript

        full_text = get_full_transcript(session_id)
        full_text = "session_id"

        if not full_text:
            print("No transcript found")
            return

        # 2️⃣ Optional polish
        polished = await polish_transcript(full_text)

        # 3️⃣ Send to AI server
        async with httpx.AsyncClient(timeout=120) as client:
            await client.post(
                AI_SERVER,
                json={
                    "session_id": session_id,
                    "transcript": polished
                }
            )

        print("Transcript sent to AI server")

    except Exception as e:
        print("TRANSCRIPT PROCESS ERROR:", e)

async def polish_transcript(text: str) -> str:
    # Remove extra spaces
    text = re.sub(r"\s+", " ", text.strip())

    # Capitalize sentences
    sentences = re.split(r'(?<=[.!?]) +', text)
    sentences = [s.capitalize() for s in sentences]

    polished = " ".join(sentences)

    # Add basic punctuation if missing
    if not polished.endswith("."):
        polished += "."

    return polished

# ============================
# GET ACTIVE SESSION
# ============================


@router.get("/active")
async def get_active_session(request: Request):
    token_user = request.state.user
    teacher_uid = token_user["uid"]

    user_doc = db.collection("users").document(teacher_uid).get()
    if not user_doc.exists:
        raise HTTPException(status_code=403, detail="User profile not found")

    user = user_doc.to_dict()
    if user.get("role") != "teacher":
        raise HTTPException(status_code=403, detail="Only teachers allowed")

    # Query active session
    sessions_ref = db.collection("sessions")
    query = (
        sessions_ref.where("teacherUid", "==", teacher_uid)
        .where("status", "==", "active")
        .limit(1)
    )

    results = query.stream()
    session = next(results, None)

    if not session:
        return {"active": False}

    data = session.to_dict()

    return {
        "active": True,
        "sessionId": data["sessionId"],
        "classId": data["classId"],
        "subject": data["subject"],
        "audioCapability": data.get("audioCapability"),
    }


# ============================
# CHECK ACTIVE SESSION FOR STUDENT
# ============================


@router.get("/active-for-student")
async def get_active_session_for_student(request: Request):
    token_user = request.state.user
    uid = token_user["uid"]

    user_doc = db.collection("users").document(uid).get()
    if not user_doc.exists:
        raise HTTPException(status_code=403, detail="User not found")

    user = user_doc.to_dict()

    if user.get("role") != "student":
        raise HTTPException(status_code=403, detail="Only students allowed")

    student_class = get_class_service(user.get("classId")).class_name

    if not student_class:
        return {"active": False}

    # Find active session for this class
    sessions_ref = db.collection("sessions")
    query = (
        sessions_ref.where("classId", "==", student_class)
        .where("status", "==", "active")
        .limit(1)
    )

    results = query.stream()
    session = next(results, None)

    if not session:
        return {"active": False}

    data = session.to_dict()

    # Fetch teacher name
    teacher_doc = db.collection("users").document(data["teacherUid"]).get()
    teacher_name = (
        teacher_doc.to_dict().get("name") if teacher_doc.exists else "Teacher"
    )

    return {
        "active": True,
        "sessionId": data["sessionId"],
        "teacherName": teacher_name,
        "subject": data["subject"],
    }
