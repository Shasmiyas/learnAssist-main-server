from dao.subject_dao import *

from models.subject_model import Subject


def create_subject_service(subject_data: Subject):
    return add_subject(subject_data)


def get_subjects_service():
    return get_all_subjects()

def get_subjects_by_class_service(classId:str):
    return get_subjects_by_class_id(classId)

def get_subject_service(subject_id: int):
    return get_subject_by_id(subject_id)

def get_subject_service(subject_ids: list[int]):
    subjects = get_subjects_by_ids(subject_ids)
    return [s.name for s in subjects]

def update_subject_service(subject_data: Subject):
    return update_subject(subject_data)


def delete_subject_service(subject_id: int):
    return delete_subject(subject_id)


def get_subjects_with_class_service():
    return get_subjects_with_class()

def get_recent_subjects_service(class_id: int,limit: int | None = None):
    return get_recent_subjects(class_id,limit)

def get_class_subject_by_teacher_id_service(teacher_id:int):
    class_subjects_dto = get_class_subject_by_teacher_id(teacher_id)
    return [s.name for s in subjects]
