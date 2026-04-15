from fastapi import APIRouter, Request
from services.subject_service import (
    create_subject_service,
    get_subjects_service,
    get_subject_service,
    update_subject_service,
    delete_subject_service,
    get_subjects_with_class_service,
    get_recent_subjects_service,
    get_subjects_by_class_service
)

from models.subject_model import Subject
from dto.subject_class_dto import SubjectClassDTO
from dto.subject_recent_dto import SubjectRecentDTO

router = APIRouter()

@router.get("/subjects/recent-transcripts", response_model=list[SubjectRecentDTO])
def get_recent_subjects(request: Request, limit: int | None = None):
    user = request.state.user
    uid = user["uid"]
    if(user["role"]):
        classId=user["classId"]
        return get_recent_subjects_service(classId,limit)
    else:
        classes=user["classes"]
        print(uid,"-",classes)
        return

@router.post("/subjects", response_model=Subject)
def create_subject(subject_data: Subject):
    return create_subject_service(subject_data)


@router.get("/subjects", response_model=list[Subject])
def get_subjects(request: Request):
    
    user=request.state.user
    
    if(user["role"]):
        classId=user["classId"]
        return get_subjects_by_class_service(classId)
    else:
        classes=user["classes"]
        


@router.get("/subjects/{subject_id}", response_model=Subject)
def get_subject(subject_id: int):
    return get_subject_service(subject_id)


@router.put("/subjects/{subject_id}", response_model=Subject)
def update_subject(subject_id: int, subject_data: Subject):
    subject_data.subject_id = subject_id
    return update_subject_service(subject_data)



@router.delete("/subjects/{subject_id}")
def delete_subject(subject_id: int):
    delete_subject_service(subject_id)
    return {"message": "Subject deleted successfully"}


@router.get("/subjects-with-class", response_model=list[SubjectClassDTO])
def get_subjects_with_class():
    return get_subjects_with_class_service()

