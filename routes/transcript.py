from fastapi import APIRouter
from models.transcript import TranscriptEvent
from services.ws_instance import ws_manager
from db.DBFunction import insert_raw_chunk

router = APIRouter()

@router.post("/internal/transcript")
async def receive_transcript(data: TranscriptEvent):

    # broadcast transcript to students
    await ws_manager.broadcast(
        data.session_id,
        {
            "type": data.type,
            "text": data.text
        }
    )

    # store only final transcript chunks
    if data.type == "final":
        insert_raw_chunk(
            session_id=data.session_id,
            text=data.text
        )

    return {"status": "sent"}
