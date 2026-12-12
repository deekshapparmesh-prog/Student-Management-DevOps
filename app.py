from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from database import (
    create_table,
    add_student,
    get_all_students,
    delete_student,
    update_student
)
import logging
import os
from collections import Counter

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger(__name__)

# Initialize database
create_table()


@app.route("/")
def home():
    all_students = get_all_students()

    # Search functionality
    search_query = request.args.get("search", "").strip().lower()

    if search_query:
        students = [
            student for student in all_students
            if search_query in student["name"].lower()
            or search_query in student["email"].lower()
            or search_query in student["course"].lower()
        ]
    else:
        students = all_students

    # Dashboard statistics
    total_students = len(all_students)

    total_courses = len({
        student["course"] for student in all_students
    })

    course_counts = Counter(
        student["course"] for student in all_students
    )

    year_counts = Counter(
        student["year"] for student in all_students
    )

    return render_template(
        "index.html",
        students=students,
        total_students=total_students,
        total_courses=total_courses,
        course_counts=course_counts,
        year_counts=year_counts,
        search_query=search_query
    )


@app.route("/add", methods=["POST"])
def add():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    course = request.form.get("course", "").strip()
    year = request.form.get("year", "").strip()

    if not all([name, email, course, year]):
        flash("All fields are required.", "error")
        return redirect(url_for("home"))

    try:
        year = int(year)

        if year < 1 or year > 5:
            raise ValueError

    except ValueError:
        flash("Year must be between 1 and 5.", "error")
        return redirect(url_for("home"))

    if add_student(name, email, course, year):
        logger.info("Student added: %s", email)
        flash("Student added successfully!", "success")
    else:
        flash("Email already exists.", "error")

    return redirect(url_for("home"))


@app.route("/edit/<int:student_id>", methods=["POST"])
def edit(student_id):
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    course = request.form.get("course", "").strip()
    year = request.form.get("year", "").strip()

    if not all([name, email, course, year]):
        flash("All fields are required.", "error")
        return redirect(url_for("home"))

    try:
        year = int(year)

        if year < 1 or year > 5:
            raise ValueError

    except ValueError:
        flash("Year must be between 1 and 5.", "error")
        return redirect(url_for("home"))

    if update_student(student_id, name, email, course, year):
        logger.info("Student updated: ID %s", student_id)
        flash("Student updated successfully!", "success")
    else:
        flash("Email already exists.", "error")

    return redirect(url_for("home"))


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete(student_id):
    delete_student(student_id)

    logger.info("Student deleted: ID %s", student_id)

    flash("Student deleted successfully!", "success")

    return redirect(url_for("home"))


@app.route("/health")
def health():
    return jsonify({
        "application": "Student Management System",
        "status": "healthy"
    }), 200


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    app.run(host=host, port=5000, debug=False)