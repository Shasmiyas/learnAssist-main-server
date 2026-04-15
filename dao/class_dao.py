from db.DBConnection import get_connection
from models.class_model import Class


def add_class(class_data: Class):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO classes (class_name)
    VALUES (%s)
    RETURNING class_id;
    """

    cursor.execute(query, (class_data.class_name,))
    class_id = cursor.fetchone()[0]

    conn.commit()
    cursor.close()
    conn.close()

    return Class(class_id=class_id, class_name=class_data.class_name)


def get_all_classes():
    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT class_id, class_name FROM classes ORDER BY class_id;"
    cursor.execute(query)

    rows = cursor.fetchall()

    classes = [
        Class(class_id=row[0], class_name=row[1])
        for row in rows
    ]

    cursor.close()
    conn.close()

    return classes


def get_class_by_id(class_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT class_id, class_name FROM classes WHERE class_id = %s;"
    cursor.execute(query, (class_id,))

    row = cursor.fetchone()

    cursor.close()
    conn.close()

    if row:
        return Class(class_id=row[0], class_name=row[1])
    
    return None

def get_class_by_name(class_name: str):
    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT class_id, class_name FROM classes WHERE class_name = %s;"
    cursor.execute(query, (class_name,))

    row = cursor.fetchone()

    cursor.close()
    conn.close()

    if row:
        return Class(class_id=row[0], class_name=row[1])
    
    return None

def get_classes_by_teacher_id(teacher_id:int):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT c.class_id, c.class_name
    FROM class c
    JOIN
    class_teachers ct
    WHERE ct.teacher_uid = %s;
    """

    cursor.execute(query, (teacher_id,))
    rows = cursor.fetchall()

    classes = [
        Class(class_id=row[0], class_name=row[1])
        for row in rows
    ]

    cursor.close()
    conn.close()

    return classes

def update_class(class_data: Class):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    UPDATE classes
    SET class_name = %s
    WHERE class_id = %s;
    """

    cursor.execute(query, (class_data.class_name, class_data.class_id))
    conn.commit()

    cursor.close()
    conn.close()

    return class_data

def get_teachers_for_class(class_name: str):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT ct.teacher_uid
    FROM class_teachers ct
    JOIN classes c ON ct.class_id = c.class_id
    WHERE c.class_name = %s
    """

    cursor.execute(query, (class_name,))
    teachers = cursor.fetchall()

    cursor.close()
    conn.close()

    return [t[0] for t in teachers]

def delete_class(class_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    query = "DELETE FROM classes WHERE class_id = %s;"
    cursor.execute(query, (class_id,))

    conn.commit()

    cursor.close()
    conn.close()

    return {"message": "Class deleted successfully"}