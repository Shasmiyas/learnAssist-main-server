from fastapi import APIRouter
from services.class_service import *
from models.class_model import Class

router = APIRouter()


@router.post("/classes", response_model=Class)
def create_class(class_data: Class):
    return create_class_service(class_data)


@router.get("/classes", response_model=list[Class])
def get_classes():
    return get_classes_service()


@router.get("/classes/{class_id}", response_model=Class)
def get_class(class_id: int):
    return get_class_by_id_service(class_id)


@router.put("/classes/{class_id}", response_model=Class)
def update_class_api(class_id: int, class_data: Class):
    class_data.class_id = class_id
    return update_class_service(class_data)


@router.delete("/classes/{class_id}")
def delete_class_api(class_id: int):
    delete_class_service(class_id)
    return {"message": "Class deleted"}