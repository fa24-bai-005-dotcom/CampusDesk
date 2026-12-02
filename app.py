from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB_PATH = Path(__file__).with_name("students.db")


def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                roll_number TEXT NOT NULL UNIQUE,
                email TEXT,
                department TEXT,
                semester TEXT,
                phone TEXT
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                attendance_date TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('Present', 'Absent')),
                UNIQUE(student_id, attendance_date),
                FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
            )
        """)


@app.route("/")
def index():
    search = request.args.get("search", "").strip()
    with get_db() as db:
        if search:
            students = db.execute("""
                SELECT * FROM students
                WHERE name LIKE ? OR roll_number LIKE ? OR department LIKE ?
                ORDER BY id DESC
            """, (f"%{search}%", f"%{search}%", f"%{search}%")).fetchall()
        else:
            students = db.execute("SELECT * FROM students ORDER BY id DESC").fetchall()

        total = db.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        present_today = db.execute("""
            SELECT COUNT(*) FROM attendance
            WHERE attendance_date = date('now','localtime') AND status = 'Present'
        """).fetchone()[0]
        absent_today = db.execute("""
            SELECT COUNT(*) FROM attendance
            WHERE attendance_date = date('now','localtime') AND status = 'Absent'
        """).fetchone()[0]
    return render_template(
        "index.html", students=students, search=search,
        total=total, present_today=present_today, absent_today=absent_today
    )


@app.route("/add", methods=["POST"])
def add_student():
    data = (
        request.form.get("name", "").strip(),
        request.form.get("roll_number", "").strip(),
        request.form.get("email", "").strip(),
        request.form.get("department", "").strip(),
        request.form.get("semester", "").strip(),
        request.form.get("phone", "").strip()
    )
    if not data[0] or not data[1]:
        flash("Student name and roll number are required.", "error")
        return redirect(url_for("index"))

    try:
        with get_db() as db:
            db.execute("""
                INSERT INTO students (name, roll_number, email, department, semester, phone)
                VALUES (?, ?, ?, ?, ?, ?)
            """, data)
        flash("Student added successfully.", "success")
    except sqlite3.IntegrityError:
        flash("That roll number already exists. Please use a unique roll number.", "error")
    return redirect(url_for("index"))


@app.route("/edit/<int:student_id>", methods=["POST"])
def edit_student(student_id):
    data = (
        request.form.get("name", "").strip(),
        request.form.get("roll_number", "").strip(),
        request.form.get("email", "").strip(),
        request.form.get("department", "").strip(),
        request.form.get("semester", "").strip(),
        request.form.get("phone", "").strip(),
        student_id
    )
    if not data[0] or not data[1]:
        flash("Student name and roll number are required.", "error")
        return redirect(url_for("index"))

    try:
        with get_db() as db:
            db.execute("""
                UPDATE students
                SET name=?, roll_number=?, email=?, department=?, semester=?, phone=?
                WHERE id=?
            """, data)
        flash("Student record updated.", "success")
    except sqlite3.IntegrityError:
        flash("That roll number is already assigned to another student.", "error")
    return redirect(url_for("index"))


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    with get_db() as db:
        db.execute("DELETE FROM students WHERE id=?", (student_id,))
    flash("Student deleted.", "success")
    return redirect(url_for("index"))


@app.route("/attendance", methods=["POST"])
def mark_attendance():
    student_id = request.form.get("student_id", type=int)
    attendance_date = request.form.get("attendance_date", "").strip()
    status = request.form.get("status", "").strip()

    if not student_id or not attendance_date or status not in ("Present", "Absent"):
        flash("Please provide a valid date and attendance status.", "error")
        return redirect(url_for("index"))

    with get_db() as db:
        exists = db.execute("SELECT id FROM students WHERE id=?", (student_id,)).fetchone()
        if not exists:
            flash("Student not found.", "error")
            return redirect(url_for("index"))
        db.execute("""
            INSERT INTO attendance (student_id, attendance_date, status)
            VALUES (?, ?, ?)
            ON CONFLICT(student_id, attendance_date)
            DO UPDATE SET status=excluded.status
        """, (student_id, attendance_date, status))
    flash("Attendance saved.", "success")
    return redirect(url_for("index"))


@app.route("/attendance/<int:student_id>")
def student_attendance(student_id):
    with get_db() as db:
        student = db.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
        records = db.execute("""
            SELECT attendance_date, status FROM attendance
            WHERE student_id=? ORDER BY attendance_date DESC
        """, (student_id,)).fetchall()
    if not student:
        flash("Student not found.", "error")
        return redirect(url_for("index"))
    return render_template("attendance.html", student=student, records=records)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)