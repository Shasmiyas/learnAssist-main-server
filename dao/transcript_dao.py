from db.DBConnection import get_connection
from models.transcript_model import Transcript


def get_all_transcripts():
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT transcript_id, chapter_id, structured_transcript, summary, created_at
    FROM transcripts
    ORDER BY created_at DESC
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return [
        Transcript(
            transcript_id=row[0],
            chapter_id=row[1],
            structured_transcript=row[2],
            summary=row[3],
            created_at=row[4]
        )
        for row in rows
    ]


def get_transcripts_by_chapter(chapter_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT transcript_id, chapter_id, summary, created_at
    FROM transcripts
    WHERE chapter_id = %s
    ORDER BY created_at DESC
    """

    cursor.execute(query, (chapter_id,))
    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return [
        Transcript(
            transcript_id=row[0],
            chapter_id=row[1],
            summary=row[2],
            created_at=row[3]
        )
        for row in rows
    ]
    
def get_transcript_by_id(transcript_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT transcript_id, chapter_id, structured_transcript, summary, created_at
    FROM transcripts
    WHERE transcript_id = %s
    """

    cursor.execute(query, (transcript_id,))
    row = cursor.fetchone()  # ✅ FIX

    cursor.close()
    conn.close()

    if not row:
        return None  # or raise error

    return Transcript(
        transcript_id=row[0],
        chapter_id=row[1],
        structured_transcript=row[2],
        summary=row[3],
        created_at=row[4]
    )

def update_transcript(transcript_id: int, structured_transcript: dict, summary: str):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    UPDATE transcripts
    SET structured_transcript = %s,
        summary = %s
    WHERE transcript_id = %s
    """

    cursor.execute(query, (structured_transcript, summary, transcript_id))

    conn.commit()
    cursor.close()
    conn.close()


def delete_transcript(transcript_id: str):
    conn = get_connection()
    cursor = conn.cursor()

    query = "DELETE FROM transcripts WHERE transcript_id = %s"

    cursor.execute(query, (transcript_id,))

    conn.commit()
    cursor.close()
    conn.close()


def delete_transcripts_by_chapter(chapter_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    query = "DELETE FROM transcripts WHERE chapter_id = %s"

    cursor.execute(query, (chapter_id,))

    conn.commit()
    cursor.close()
    conn.close()