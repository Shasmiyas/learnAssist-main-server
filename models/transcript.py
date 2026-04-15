from pydantic import BaseModel

class TranscriptEvent(BaseModel):
    session_id: str
    type: str
    text: str
