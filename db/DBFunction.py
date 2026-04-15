from db.DBConnection import get_connection



def create_subjects_table():
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    CREATE TABLE IF NOT EXISTS subjects (
        subject_id SERIAL PRIMARY KEY,
        name VARCHAR(100) NOT NULL
    );
    """

    cursor.execute(query)
    conn.commit()
    cursor.close()
    conn.close()
    
def create_chapters_table():
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    CREATE TABLE IF NOT EXISTS chapters (
        chapter_id SERIAL PRIMARY KEY,
        subject_id INT REFERENCES subjects(subject_id) ON DELETE CASCADE,
        name VARCHAR(150) NOT NULL
    );
    """

    cursor.execute(query)
    conn.commit()
    cursor.close()
    conn.close()

def create_transcripts_table():
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    CREATE TABLE IF NOT EXISTS transcripts (
        transcript_id SERIAL PRIMARY KEY,
        session_id VARCHAR(100) NOT NULL,
        chapter_id INT REFERENCES chapters(chapter_id) ON DELETE CASCADE,
        raw_transcript TEXT,
        structured_transcript JSONB,
        summary TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """

    cursor.execute(query)
    conn.commit()
    cursor.close()
    conn.close()
    
def create_key_concepts_table():
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    CREATE TABLE IF NOT EXISTS key_concepts (
        concept_id SERIAL PRIMARY KEY,
        transcript_id INT REFERENCES transcripts(transcript_id) ON DELETE CASCADE,
        concept VARCHAR(200)
    );
    """

    cursor.execute(query)
    conn.commit()
    cursor.close()
    conn.close()
    
def create_subjects_table():
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    CREATE TABLE IF NOT EXISTS subjects (
        subject_id SERIAL PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        class_id INT
    );
    """

    cursor.execute(query)
    conn.commit()
    cursor.close()
    conn.close()
    
def create_classes_table():
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    CREATE TABLE IF NOT EXISTS classes (
        class_id SERIAL PRIMARY KEY,
        class_name VARCHAR(50) NOT NULL UNIQUE
    );
    """

    cursor.execute(query)
    conn.commit()
    cursor.close()
    conn.close()

import json

def insert_raw_chunk(session_id: str, text: str):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO raw_transcript_chunks (session_id, text)
        VALUES (%s, %s)
        """,
        (session_id, text)
    )

    conn.commit()
    cursor.close()
    conn.close()
    
def get_full_transcript(session_id: str):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT text
        FROM raw_transcript_chunks
        WHERE session_id = %s
        ORDER BY created_at
        """,
        (session_id,)
    )

    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return " ".join(row[0] for row in rows)

def store_structured_transcript(session_id, chapter_id, structured_transcript, summary):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO transcripts
        (session_id, chapter_id, structured_transcript, summary)
        VALUES (%s, %s, %s, %s)
        """,
        (session_id, chapter_id, json.dumps(structured_transcript), summary)
    )

    conn.commit()
    cursor.close()
    conn.close()

def get_transcript_by_session(session_id):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT *
    FROM transcripts
    WHERE session_id = %s;
    """

    cursor.execute(query, (session_id,))
    result = cursor.fetchone()

    cursor.close()
    conn.close()

    return result

def initialize_tables():
    create_subjects_table()
    create_chapters_table()
    create_transcripts_table()
    create_key_concepts_table()
