from dao.chapter_dao import *


def create_chapter_service(subject_id: int, name: str):
    return create_chapter(subject_id, name)


def get_all_chapters_service():
    return get_all_chapters()


def get_chapters_by_subject_service(subject_id: int):
    return get_chapters_by_subject_id(subject_id)


def update_chapter_service(chapter_id: int, name: str):
    update_chapter(chapter_id, name)


def delete_chapter_service(chapter_id: int):
    delete_chapter(chapter_id)


def delete_chapters_by_subject_service(subject_id: int):
    delete_chapters_by_subject_id(subject_id)