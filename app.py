from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from database import create_table, add_student, get_all_students, delete_student
import logging
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")

# Configure application logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger(__name__)

# Initialize database
create_table()


@app.route("/")
def home():
    students = get_all_students()
    return render_template("index.html", students=students)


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