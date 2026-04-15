from pydantic import BaseModel
from datetime import datetime


class SubjectRecentDTO(BaseModel):
    subject_id: int
    subject_name: str
    chapter_id: int
    chapter_name: str
    icon_name: str
    last_transcript_time: datetime
    transcript_id: int