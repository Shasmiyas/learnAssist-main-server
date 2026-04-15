from db.DBConnection import get_connection
from models.subject_model import Subject
from models.class_model import Class
from dto.subject_class_dto import SubjectClassDTO
from dto.class_subject_dto import ClassSubjectDTO
from dto.subject_recent_dto import SubjectRecentDTO
from psycopg2.extras import RealDictCursor


def add_subject(subject: Subject):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO subjects (name, class_id)
    VALUES (%s, %s)
    RETURNING subject_id;
    """

    cursor.execute(query, (subject.name, subject.class_id))
    subject_id = cursor.fetchone()[0]

    conn.commit()
    cursor.close()
    conn.close()

    return Subject(subject_id=subject_id, name=subject.name, class_id=subject.class_id)


def get_all_subjects():
    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT subject_id, name, class_id, icon_name FROM subjects ORDER BY subject_id;"
    cursor.execute(query)

    rows = cursor.fetchall()

    subjects = [
        Subject(subject_id=row[0], name=row[1], class_id=row[2], icon_name=row[3])
        for row in rows
    ]
    print(subjects)
    cursor.close()
    conn.close()

    return subjects


def get_subjects_by_class_id(class_id: str):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT s.subject_id, s.name, s.icon_name
    FROM subjects s
    JOIN classes c ON s.class_id = c.class_id
    WHERE c.class_id = %s
    """

    cursor.execute(query, (class_id,))
    rows = cursor.fetchall()

    subjects = [
        Subject(subject_id=row[0], name=row[1], icon_name=row[2]) for row in rows
    ]

    cursor.close()
    conn.close()

    return subjects


def get_subject_by_id(subject_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT subject_id, name, class_id FROM subjects WHERE subject_id = %s;"
    cursor.execute(query, (subject_id,))

    row = cursor.fetchone()

    cursor.close()
    conn.close()

    if row:
        return Subject(subject_id=row[0], name=row[1], class_id=row[2])

    return None


def get_subjects_by_class_id(class_id: str):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT s.subject_id, s.name, s.icon_name
    FROM subjects s
    JOIN classes c ON s.class_id = c.class_id
    WHERE c.class_id = %s
    """

    cursor.execute(query, (class_id,))
    rows = cursor.fetchall()

    subjects = [
        Subject(subject_id=row[0], name=row[1], icon_name=row[2]) for row in rows
    ]

    cursor.close()
    conn.close()

    return subjects


def get_class_subjects_by_teacher_id(teacher_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    query = """SELECT 
            c.class_id,
            c.class_name,
            s.subject_id,
            s.name,
            s.icon_name
        FROM class c
        JOIN class_teachers ct ON c.class_id = ct.class_id
        JOIN subjects s ON s.class_id = c.class_id
        WHERE ct.teacher_uid = %s;"""
        
    cursor.execute(query, (teacher_id,))
    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return rows


def get_subjects_by_ids(subject_ids: list[int]):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT subject_id, name
    FROM subjects
    WHERE subject_id = ANY(%s);
    """

    cursor.execute(query, (subject_ids,))
    rows = cursor.fetchall()

    subjects = [Subject(subject_id=row[0], name=row[1]) for row in rows]

    cursor.close()
    conn.close()

    return subjects


def update_subject(subject: Subject):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    UPDATE subjects
    SET name = %s, class_id = %s
    WHERE subject_id = %s;
    """

    cursor.execute(query, (subject.name, subject.class_id, subject.subject_id))

    conn.commit()
    cursor.close()
    conn.close()

    return subject


def delete_subject(subject_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    query = "DELETE FROM subjects WHERE subject_id = %s;"
    cursor.execute(query, (subject_id,))

    conn.commit()
    cursor.close()
    conn.close()

    return {"message": "Subject deleted successfully"}


def get_subjects_with_class():
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT 
        s.subject_id,
        s.name,
        c.class_id,
        c.class_name
    FROM subjects s
    JOIN classes c
    ON s.class_id = c.class_id
    ORDER BY s.subject_id;
    """

    cursor.execute(query)

    rows = cursor.fetchall()

    result = [
        SubjectClassDTO(
            subject_id=row[0],
            subject_name=row[1],
            class_details=Class(class_id=row[2], class_name=row[3]),
        )
        for row in rows
    ]

    cursor.close()
    conn.close()

    return result


def get_recent_subjects(class_id: int, limit: int | None = None):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT *
    FROM (
        SELECT DISTINCT ON (s.subject_id)
            s.subject_id,
            s.name AS subject_name,
            s.icon_name,
            c.chapter_id,
            c.name,
            t.created_at AS last_transcript_time,
            t.transcript_id
        FROM subjects s
        JOIN chapters c ON s.subject_id = c.subject_id
        JOIN transcripts t ON c.chapter_id = t.chapter_id
        
        WHERE s.class_id = %s
        
        ORDER BY s.subject_id, t.created_at DESC
    ) latest_subjects
    ORDER BY last_transcript_time DESC
    """

    if limit:
        query += " LIMIT %s"
        cursor.execute(query, (class_id, limit))
    else:
        cursor.execute(query, (class_id,))

    rows = cursor.fetchall()

    result = [
        SubjectRecentDTO(
            subject_id=row[0],
            subject_name=row[1],
            icon_name=row[2],
            chapter_id=row[3],
            chapter_name=row[4],
            last_transcript_time=row[5],
            transcript_id=row[6],
        )
        for row in rows
    ]

    cursor.close()
    conn.close()

    return result
