from fastapi import APIRouter
from pydantic import BaseModel
from db.DBFunction import store_structured_transcript as db_store_structured_transcript

router = APIRouter(prefix="/transcripts")


class StructuredTranscript(BaseModel):
    session_id: str
    chapter_id: int
    structured_notes: dict
    summary: str


@router.post("/structured")
async def store_structured_transcript(data: StructuredTranscript):

    db_store_structured_transcript(
        session_id=data.session_id,
        chapter_id=data.chapter_id,
        structured_transcript=data.structured_notes,
        summary=data.summary
    )

    return {"status": "stored"}

from fastapi import APIRouter
from models.transcript_model import TranscriptUpdate
from services.transcript_service import *

router = APIRouter(prefix="/transcripts", tags=["Transcripts"])


@router.get("/")
def get_all_transcripts():
    return get_all_transcripts_service()


@router.get("/chapter/{chapter_id}")
def get_transcripts_by_chapter(chapter_id: int):
    return get_transcripts_by_chapter_service(chapter_id)

@router.get("/{transcript_id}")
def get_transcript_by_id(transcript_id: int):
    return get_transcript_by_id_service(transcript_id)


@router.put("/{transcript_id}")
def update_transcript(transcript_id: int, data: TranscriptUpdate):
    update_transcript_service(
        transcript_id,
        data.structured_transcript,
        data.summary
    )
    return {"message": "Transcript updated"}


@router.delete("/{transcript_id}")
def delete_transcript(transcript_id: int):
    delete_transcript_service(transcript_id)
    return {"message": "Transcript deleted"}


@router.delete("/chapter/{chapter_id}")
def delete_transcripts_by_chapter(chapter_id: int):
    delete_transcripts_by_chapter_service(chapter_id)
    return {"message": "All transcripts deleted for chapter"}