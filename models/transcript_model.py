from pydantic import BaseModel, ConfigDict
from typing import Dict
from typing import Optional
from datetime import datetime


class Transcript(BaseModel):
    transcript_id: int
    chapter_id: int
    structured_transcript: Optional[Dict]=None
    summary: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class TranscriptUpdate(BaseModel):
    structured_transcript: Dict
    summary: str
    
    model_config = ConfigDict(from_attributes=True)
    