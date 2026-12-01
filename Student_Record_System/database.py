"""SQLite database helper functions for the Student Record Management System."""

from contextlib import contextmanager
import os
import sqlite3
from config import Config


@contextmanager
def get_db_connection(db_path=None):
    """Yield a SQLite connection with Row factory enabled and close it on exit."""
    target_path = db_path or Config.DATABASE_PATH
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    conn = sqlite3.connect(target_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db(db_path=None):
    """Initialize the database and create the students table if it does not exist."""
    with get_db_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_number TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT NOT NULL,
                dob TEXT NOT NULL,
                gender TEXT NOT NULL,
                department TEXT NOT NULL,
                semester INTEGER NOT NULL CHECK (semester BETWEEN 1 AND 8),
                cgpa REAL NOT NULL CHECK (cgpa >= 0.0 AND cgpa <= 10.0),
                address TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'Active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


def get_all_students(
    search=None, department=None, semester=None, status=None, db_path=None
):
    """Fetch students with optional search and filter criteria."""
    query = "SELECT * FROM students WHERE 1=1"
    params = []

    if search:
        like_term = f"%{search.strip()}%"
        query += " AND (roll_number LIKE ? OR full_name LIKE ? OR email LIKE ?)"
        params.extend([like_term, like_term, like_term])

    if department:
        query += " AND department = ?"
        params.append(department)

    if semester:
        query += " AND semester = ?"
        params.append(int(semester))

    if status:
        query += " AND status = ?"
        params.append(status)

    query += " ORDER BY id DESC"

    with get_db_connection(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
    return rows


def get_student_by_id(student_id, db_path=None):
    """Fetch a single student record by primary key ID."""
    with get_db_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM students WHERE id = ?", (student_id,)
        ).fetchone()
    return row


def create_student(data, db_path=None):
    """Insert a new student record and return the newly created ID."""
    with get_db_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO students (
                roll_number, full_name, email, phone, dob,
                gender, department, semester, cgpa, address, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["roll_number"],
                data["full_name"],
                data["email"],
                data["phone"],
                data["dob"],
                data["gender"],
                data["department"],
                data["semester"],
                data["cgpa"],
                data["address"],
                data["status"],
            ),
        )
        conn.commit()
        return cursor.lastrowid


def update_student(student_id, data, db_path=None):
    """Update an existing student record by ID."""
    with get_db_connection(db_path) as conn:
        cursor = conn.execute(
            """
            UPDATE students
            SET roll_number = ?,
                full_name = ?,
                email = ?,
                phone = ?,
                dob = ?,
                gender = ?,
                department = ?,
                semester = ?,
                cgpa = ?,
                address = ?,
                status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                data["roll_number"],
                data["full_name"],
                data["email"],
                data["phone"],
                data["dob"],
                data["gender"],
                data["department"],
                data["semester"],
                data["cgpa"],
                data["address"],
                data["status"],
                student_id,
            ),
        )
        conn.commit()
        return cursor.rowcount > 0


def delete_student(student_id, db_path=None):
    """Delete a student record by ID. Returns True if a row was deleted."""
    with get_db_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
        conn.commit()
        return cursor.rowcount > 0


def get_dashboard_stats(db_path=None):
    """Compute summary statistics and recent students for the dashboard."""
    with get_db_connection(db_path) as conn:
        summary = conn.execute(
            """
            SELECT
                COUNT(*) AS total_students,
                SUM(CASE WHEN status = 'Active' THEN 1 ELSE 0 END) AS active_students,
                ROUND(AVG(cgpa), 2) AS avg_cgpa,
                COUNT(DISTINCT department) AS total_departments
            FROM students
            """
        ).fetchone()

        dept_breakdown = conn.execute(
            """
            SELECT department, COUNT(*) AS count, ROUND(AVG(cgpa), 2) AS avg_cgpa
            FROM students
            GROUP BY department
            ORDER BY count DESC, department ASC
            """
        ).fetchall()

        recent_students = conn.execute(
            """
            SELECT * FROM students
            ORDER BY id DESC
            LIMIT 5
            """
        ).fetchall()

    return {
        "total_students": summary["total_students"] or 0,
        "active_students": summary["active_students"] or 0,
        "avg_cgpa": summary["avg_cgpa"] if summary["avg_cgpa"] is not None else 0.0,
        "total_departments": summary["total_departments"] or 0,
        "dept_breakdown": dept_breakdown,
        "recent_students": recent_students,
    }
