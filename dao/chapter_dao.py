from db.DBConnection import get_connection
from models.chapter_model import Chapter


def create_chapter(subject_id: int, name: str):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO chapters (subject_id, name)
    VALUES (%s, %s)
    RETURNING chapter_id
    """

    cursor.execute(query, (subject_id, name))
    chapter_id = cursor.fetchone()[0]

    conn.commit()
    cursor.close()
    conn.close()

    return chapter_id


def get_all_chapters():
    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT chapter_id, subject_id, name FROM chapters"

    cursor.execute(query)
    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return [
        Chapter(
            chapter_id=row[0],
            subject_id=row[1],
            name=row[2]
        )
        for row in rows
    ]


def get_chapters_by_subject_id(subject_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT chapter_id, subject_id, name
    FROM chapters
    WHERE subject_id = %s
    """

    cursor.execute(query, (subject_id,))
    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return [
        Chapter(
            chapter_id=row[0],
            subject_id=row[1],
            name=row[2]
        )
        for row in rows
    ]


def update_chapter(chapter_id: int, name: str):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    UPDATE chapters
    SET name = %s
    WHERE chapter_id = %s
    """

    cursor.execute(query, (name, chapter_id))

    conn.commit()
    cursor.close()
    conn.close()


def delete_chapter(chapter_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    query = "DELETE FROM chapters WHERE chapter_id = %s"

    cursor.execute(query, (chapter_id,))

    conn.commit()
    cursor.close()
    conn.close()


def delete_chapters_by_subject_id(subject_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    query = "DELETE FROM chapters WHERE subject_id = %s"

    cursor.execute(query, (subject_id,))

    conn.commit()
    cursor.close()
    conn.close()