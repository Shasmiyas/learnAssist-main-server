from models.class_model import Class
from dao.class_dao import (
    add_class,
    get_all_classes,
    get_class_by_id,
    get_classes_by_teacher_id,
    get_class_by_name,
    get_teachers_for_class,
    update_class,
    delete_class
)

from models.class_model import Class


def create_class_service(class_data: Class):
    return add_class(class_data)


def get_classes_service():
    return get_all_classes()


def get_class_by_id_service(class_id: int):
    return get_class_by_id(class_id)

def is_class_exists(class_name: str):
    if(get_class_by_name(class_name).class_id):
        return True
    return False

def get_classes_service(teacher_id:int):
    classes = get_classes_by_teacher_id(teacher_id)
    return [class_to_dict(c) for c in classes]

def get_teachers_for_class_service(class_name: Class):
    return get_teachers_for_class(class_name)

def update_class_service(class_data: Class):
    return update_class(class_data)


def delete_class_service(class_id: int):
    return delete_class(class_id)

def class_to_dict(c):
    return {
        "id": c.id,
        "class_name": c.class_name
    }