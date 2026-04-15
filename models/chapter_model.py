from pydantic import BaseModel

class Chapter(BaseModel):
    chapter_id: int
    subject_id: int
    name: str


class ChapterCreate(BaseModel):
    subject_id: int
    name: str


class ChapterUpdate(BaseModel):
    name: str