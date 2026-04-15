from dao.transcript_dao import *


def get_all_transcripts_service():
    return get_all_transcripts()


def get_transcripts_by_chapter_service(chapter_id: int):
    return get_transcripts_by_chapter(chapter_id)

def get_transcript_by_id_service(transcript_id: int):
    return get_transcript_by_id(transcript_id)


def update_transcript_service(transcript_id: int, structured_transcript: dict, summary: str):
    update_transcript(transcript_id, structured_transcript, summary)


def delete_transcript_service(transcript_id: int):
    delete_transcript(transcript_id)


def delete_transcripts_by_chapter_service(chapter_id: int):
    delete_transcripts_by_chapter(chapter_id)