from fastapi import APIRouter
from models.chapter_model import ChapterCreate, ChapterUpdate
from services.chapter_service import *

router = APIRouter(prefix="/chapters", tags=["Chapters"])


@router.post("/")
def create_chapter(data: ChapterCreate):
    chapter_id = create_chapter_service(data.subject_id, data.name)
    return {"chapter_id": chapter_id}


@router.get("/")
def get_all_chapters():
    return get_all_chapters_service()


@router.get("/subject/{subject_id}")
def get_chapters_by_subject(subject_id: int):
    return get_chapters_by_subject_service(subject_id)


@router.put("/{chapter_id}")
def update_chapter(chapter_id: int, data: ChapterUpdate):
    update_chapter_service(chapter_id, data.name)
    return {"message": "Chapter updated successfully"}


@router.delete("/{chapter_id}")
def delete_chapter(chapter_id: int):
    delete_chapter_service(chapter_id)
    return {"message": "Chapter deleted successfully"}


@router.delete("/subject/{subject_id}")
def delete_chapters_by_subject(subject_id: int):
    delete_chapters_by_subject_service(subject_id)
    return {"message": "Chapters deleted for subject"}