import httpx
import asyncio
import json
import time

from fastapi import FastAPI, Request, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from firebase_admin import auth
from google.cloud import firestore
from db.firestore import db, get_user

from auth.login import router as auth_router
from auth.middleware import auth_middleware
from auth.logout import router as logout_router
from auth.sessions import router as sessions_router
from routes.transcript import router as transcript_router
from routes.transcripts import router as transcripts_router
from routes.class_router import router as class_router
from routes.subject_router import router as subject_router
from routes.chapter_router import router as chapter_router
from routes.user import router as user_router

from services.ws_instance import ws_manager
from services.class_service import *
from services.subject_service import *


app = FastAPI(title="Session / Gateway Server")

STT_SERVER_IP = "localhost:8001"


# =========================
# CORS
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# AUTH MIDDLEWARE
# =========================
app.middleware("http")(auth_middleware)

app.include_router(auth_router)
app.include_router(logout_router)
app.include_router(sessions_router, prefix="/sessions")
app.include_router(transcripts_router)
app.include_router(transcript_router)
app.include_router(class_router)
app.include_router(subject_router)
app.include_router(chapter_router)
app.include_router(user_router)


# =========================
# HEALTH
# =========================
@app.get("/health")
def health():
    return {"status": "ok"}


# =========================
# PROFILE
# =========================
@app.get("/me")
def me(request: Request):

    decoded = request.state.user
    uid = decoded["uid"]

    user = get_user(uid)

    if not user:
        return JSONResponse(
            status_code=404,
            content={"detail": "User not found"},
        )

    role = user.get("role")

    response = {
        "uid": uid,
        "role": role,
        "name": user.get("name"),
        "active": user.get("active", True),
    }

    # STUDENT
    if role == "student":
        response["classId"] = get_class_service(user.get("classId")).class_name
        response["rollNo"] = user.get("rollNo")
        response["supportType"] = user.get("supportType")

    # TEACHER
    elif role == "teacher":
        response["classes"] = get_classes_service(user.get("uid"))
        response["subjects"] = get_subject_service(user.get("uid"))

    return response


# =========================
# SEND AUDIO TO STT
# =========================
async def send_to_stt(session_id: str, audio_bytes: bytes, capability: str):
    try:
        async with httpx.AsyncClient() as client:
            await client.post(
                f"http://{STT_SERVER_IP}/stt/{session_id}",
                files={
                    "file": ("chunk.wav", audio_bytes, "audio/wav")
                },
                headers={
                    "X-Audio-Capability": capability or ""
                },
                timeout=60.0
            )
    except Exception as e:
        print("STT ERROR:", e)


# =========================
# WEBSOCKET ENDPOINT
# =========================
@app.websocket("/ws/{session_id}")
async def ws_endpoint(websocket: WebSocket, session_id: str):

    token = websocket.query_params.get("token")
    role = websocket.query_params.get("role")

    if not token:
        await websocket.close(code=1008)
        return

    # =========================
    # VERIFY FIREBASE TOKEN
    # =========================
    try:
        decoded = auth.verify_id_token(token, check_revoked=True)
        uid = decoded["uid"]
    except Exception:
        await websocket.close(code=1008)
        return

    # =========================
    # VERIFY SESSION EXISTS
    # =========================
    session_ref = db.collection("sessions").document(session_id)
    session_doc = session_ref.get()

    if not session_doc.exists:
        await websocket.close(code=1008)
        return

    session_data = session_doc.to_dict()

    if session_data.get("status") != "active":
        await websocket.close(code=1008)
        return

    # =========================
    # CONNECT
    # =========================
    await ws_manager.connect(session_id,uid, websocket)
    print(f"{role} ({uid}) connected to {session_id}")

    # =========================
    # STUDENT JOIN TRACKING
    # =========================
    if role == "student":
        session_ref.update({
            "joinedStudents": firestore.ArrayUnion([uid])
        })

    # =========================
    # STREAMING LOGIC
    # =========================
    audio_buffer = bytearray()
    capability = None  # 🔥 IMPORTANT FIX

    try:
        while True:

            if role == "teacher":
                message = await websocket.receive()

                # CONFIG MESSAGE
                if message.get("text"):
                    data = json.loads(message["text"])
                    if data.get("type") == "config":
                        capability = data.get("capability")
                        print("Capability received:", capability)

                # AUDIO BYTES
                elif message.get("bytes"):
                    chunk = message["bytes"]
                    audio_buffer.extend(chunk)
                    print("📥 MAIN SERVER RECEIVED AUDIO CHUNK:", len(chunk))

                    total_start = time.perf_counter()
                    
                    # ~1 second PCM16 16kHz mono = 32000 bytes
                    if len(audio_buffer) > 32000:
                        req_send_at=time.perf_counter()
                        total_time_ms = (req_send_at - total_start) * 1000
                        print("request sends after : ",round(total_time_ms, 2))
                        asyncio.create_task(
                            send_to_stt(
                                session_id,
                                bytes(audio_buffer),
                                capability,
                            )
                        )
                        audio_buffer.clear()

            else:
                # Students just keep connection alive
                await websocket.receive_text()

    except Exception:
        print("Disconnected:", uid)
        ws_manager.disconnect(session_id, uid)

        # REMOVE STUDENT ON DISCONNECT
        if role == "student":
            session_ref.update({
                "joinedStudents": firestore.ArrayRemove([uid])
            })
