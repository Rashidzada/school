"""
database.py
SQLite data layer for the School Management App.
Handles schema creation and CRUD operations for:
Teachers, Courses, Students, Enrollments, Payments.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "school.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS teachers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            subject TEXT,
            phone TEXT,
            email TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            teacher_id INTEGER,
            fee REAL NOT NULL DEFAULT 0,
            FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE SET NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            address TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            enrollment_date TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER,
            amount REAL NOT NULL,
            payment_date TEXT NOT NULL,
            method TEXT,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE SET NULL
        )
    """)

    conn.commit()
    conn.close()


# ---------- TEACHERS ----------

def add_teacher(name, subject, phone, email):
    conn = get_connection()
    conn.execute(
        "INSERT INTO teachers (name, subject, phone, email) VALUES (?, ?, ?, ?)",
        (name, subject, phone, email),
    )
    conn.commit()
    conn.close()


def update_teacher(teacher_id, name, subject, phone, email):
    conn = get_connection()
    conn.execute(
        "UPDATE teachers SET name=?, subject=?, phone=?, email=? WHERE id=?",
        (name, subject, phone, email, teacher_id),
    )
    conn.commit()
    conn.close()


def delete_teacher(teacher_id):
    conn = get_connection()
    conn.execute("DELETE FROM teachers WHERE id=?", (teacher_id,))
    conn.commit()
    conn.close()


def get_teachers():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM teachers ORDER BY id").fetchall()
    conn.close()
    return rows


# ---------- COURSES ----------

def add_course(name, teacher_id, fee):
    conn = get_connection()
    conn.execute(
        "INSERT INTO courses (name, teacher_id, fee) VALUES (?, ?, ?)",
        (name, teacher_id, fee),
    )
    conn.commit()
    conn.close()


def update_course(course_id, name, teacher_id, fee):
    conn = get_connection()
    conn.execute(
        "UPDATE courses SET name=?, teacher_id=?, fee=? WHERE id=?",
        (name, teacher_id, fee, course_id),
    )
    conn.commit()
    conn.close()


def delete_course(course_id):
    conn = get_connection()
    conn.execute("DELETE FROM courses WHERE id=?", (course_id,))
    conn.commit()
    conn.close()


def get_courses():
    conn = get_connection()
    rows = conn.execute("""
        SELECT courses.id, courses.name, courses.fee,
               teachers.id as teacher_id, teachers.name as teacher_name
        FROM courses
        LEFT JOIN teachers ON courses.teacher_id = teachers.id
        ORDER BY courses.id
    """).fetchall()
    conn.close()
    return rows


# ---------- STUDENTS ----------

def add_student(name, phone, email, address):
    conn = get_connection()
    conn.execute(
        "INSERT INTO students (name, phone, email, address) VALUES (?, ?, ?, ?)",
        (name, phone, email, address),
    )
    conn.commit()
    conn.close()


def update_student(student_id, name, phone, email, address):
    conn = get_connection()
    conn.execute(
        "UPDATE students SET name=?, phone=?, email=?, address=? WHERE id=?",
        (name, phone, email, address, student_id),
    )
    conn.commit()
    conn.close()


def delete_student(student_id):
    conn = get_connection()
    conn.execute("DELETE FROM students WHERE id=?", (student_id,))
    conn.commit()
    conn.close()


def get_students():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM students ORDER BY id").fetchall()
    conn.close()
    return rows


# ---------- ENROLLMENTS ----------

def add_enrollment(student_id, course_id, enrollment_date):
    conn = get_connection()
    conn.execute(
        "INSERT INTO enrollments (student_id, course_id, enrollment_date) VALUES (?, ?, ?)",
        (student_id, course_id, enrollment_date),
    )
    conn.commit()
    conn.close()


def delete_enrollment(enrollment_id):
    conn = get_connection()
    conn.execute("DELETE FROM enrollments WHERE id=?", (enrollment_id,))
    conn.commit()
    conn.close()


def get_enrollments():
    conn = get_connection()
    rows = conn.execute("""
        SELECT enrollments.id, enrollments.enrollment_date,
               students.id as student_id, students.name as student_name,
               courses.id as course_id, courses.name as course_name
        FROM enrollments
        JOIN students ON enrollments.student_id = students.id
        JOIN courses ON enrollments.course_id = courses.id
        ORDER BY enrollments.id
    """).fetchall()
    conn.close()
    return rows


# ---------- PAYMENTS ----------

def add_payment(student_id, course_id, amount, payment_date, method):
    conn = get_connection()
    conn.execute(
        "INSERT INTO payments (student_id, course_id, amount, payment_date, method) "
        "VALUES (?, ?, ?, ?, ?)",
        (student_id, course_id, amount, payment_date, method),
    )
    conn.commit()
    conn.close()


def delete_payment(payment_id):
    conn = get_connection()
    conn.execute("DELETE FROM payments WHERE id=?", (payment_id,))
    conn.commit()
    conn.close()


def get_payments():
    conn = get_connection()
    rows = conn.execute("""
        SELECT payments.id, payments.amount, payments.payment_date, payments.method,
               students.id as student_id, students.name as student_name,
               courses.id as course_id, courses.name as course_name
        FROM payments
        JOIN students ON payments.student_id = students.id
        LEFT JOIN courses ON payments.course_id = courses.id
        ORDER BY payments.id
    """).fetchall()
    conn.close()
    return rows
