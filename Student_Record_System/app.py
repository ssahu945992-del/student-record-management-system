"""Main Flask application for the Student Record Management System."""

import csv
import io
import re
import sqlite3
from flask import (
    Flask,
    Response,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)

from config import Config
from database import (
    create_student,
    delete_student,
    get_all_students,
    get_dashboard_stats,
    get_student_by_id,
    init_db,
    update_student,
)
from seed_data import seed_sample_students


def parse_and_validate_student(form_data, config):
    """Extract, normalize, and validate student form fields.

    Returns (cleaned_data, errors_list).
    """
    errors = []

    roll_number = form_data.get("roll_number", "").strip().upper()
    full_name = form_data.get("full_name", "").strip()
    email = form_data.get("email", "").strip().lower()
    phone = form_data.get("phone", "").strip()
    dob = form_data.get("dob", "").strip()
    gender = form_data.get("gender", "").strip()
    department = form_data.get("department", "").strip()
    semester_raw = form_data.get("semester", "").strip()
    cgpa_raw = form_data.get("cgpa", "").strip()
    address = form_data.get("address", "").strip()
    status = form_data.get("status", "Active").strip() or "Active"

    if not roll_number or len(roll_number) < 3:
        errors.append("Roll Number is required (at least 3 characters).")
    if not full_name or len(full_name) < 2:
        errors.append("Full Name is required (at least 2 characters).")
    if not email or not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        errors.append("Please enter a valid Email address.")
    if not phone or not re.match(r"^[0-9+\-\s]{7,15}$", phone):
        errors.append("Please enter a valid Phone number (7-15 digits).")
    if not dob:
        errors.append("Date of Birth is required.")
    if gender not in config["GENDERS"]:
        errors.append("Please select a valid Gender.")
    if department not in config["DEPARTMENTS"]:
        errors.append("Please select a valid Department.")

    semester = None
    try:
        semester = int(semester_raw)
        if semester not in config["SEMESTERS"]:
            errors.append("Semester must be between 1 and 8.")
    except ValueError:
        errors.append("Semester must be a whole number between 1 and 8.")

    cgpa = None
    try:
        cgpa = round(float(cgpa_raw), 2)
        if cgpa < 0.0 or cgpa > 10.0:
            errors.append("CGPA must be between 0.00 and 10.00.")
    except ValueError:
        errors.append("CGPA must be a valid decimal number (e.g., 8.50).")

    if status not in config["STATUSES"]:
        errors.append("Please select a valid Status.")

    cleaned = {
        "roll_number": roll_number,
        "full_name": full_name,
        "email": email,
        "phone": phone,
        "dob": dob,
        "gender": gender,
        "department": department,
        "semester": semester if semester is not None else semester_raw,
        "cgpa": cgpa if cgpa is not None else cgpa_raw,
        "address": address,
        "status": status,
    }
    return cleaned, errors


def create_app(test_config=None):
    """Application factory to create and configure the Flask app."""
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    db_path = app.config["DATABASE_PATH"]
    init_db(db_path)

    @app.context_processor
    def inject_choices():
        """Make common dropdown choices available in all templates."""
        return {
            "departments": app.config["DEPARTMENTS"],
            "genders": app.config["GENDERS"],
            "statuses": app.config["STATUSES"],
            "semesters": app.config["SEMESTERS"],
        }

    @app.route("/")
    def index():
        """Render the dashboard with summary cards and recent students."""
        stats = get_dashboard_stats(db_path)
        return render_template("index.html", stats=stats)

    @app.route("/students")
    def list_students():
        """Display all students with optional search and filter parameters."""
        search = request.args.get("search", "").strip()
        department = request.args.get("department", "").strip()
        semester = request.args.get("semester", "").strip()
        status = request.args.get("status", "").strip()

        students = get_all_students(
            search=search or None,
            department=department or None,
            semester=semester or None,
            status=status or None,
            db_path=db_path,
        )
        return render_template(
            "students.html",
            students=students,
            filters={
                "search": search,
                "department": department,
                "semester": semester,
                "status": status,
            },
        )

    @app.route("/students/add", methods=["GET", "POST"])
    def add_student():
        """Handle creating a new student record."""
        if request.method == "POST":
            cleaned, errors = parse_and_validate_student(request.form, app.config)
            if errors:
                for err in errors:
                    flash(err, "danger")
                return render_template("add_student.html", student=cleaned), 400

            try:
                new_id = create_student(cleaned, db_path=db_path)
                flash(
                    f"Student '{cleaned['full_name']}' ({cleaned['roll_number']}) added successfully!",
                    "success",
                )
                return redirect(url_for("view_student", student_id=new_id))
            except sqlite3.IntegrityError:
                flash(
                    "A student with this Roll Number or Email already exists.",
                    "danger",
                )
                return render_template("add_student.html", student=cleaned), 400

        return render_template("add_student.html", student={})

    @app.route("/students/<int:student_id>")
    def view_student(student_id):
        """Display full details for a single student."""
        student = get_student_by_id(student_id, db_path=db_path)
        if not student:
            return render_template("404.html"), 404
        return render_template("view_student.html", student=student)

    @app.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
    def edit_student(student_id):
        """Handle editing an existing student record."""
        student = get_student_by_id(student_id, db_path=db_path)
        if not student:
            return render_template("404.html"), 404

        if request.method == "POST":
            cleaned, errors = parse_and_validate_student(request.form, app.config)
            if errors:
                for err in errors:
                    flash(err, "danger")
                cleaned["id"] = student_id
                return render_template("edit_student.html", student=cleaned), 400

            try:
                update_student(student_id, cleaned, db_path=db_path)
                flash(
                    f"Student '{cleaned['full_name']}' updated successfully!",
                    "success",
                )
                return redirect(url_for("view_student", student_id=student_id))
            except sqlite3.IntegrityError:
                flash(
                    "Another student already uses this Roll Number or Email.",
                    "danger",
                )
                cleaned["id"] = student_id
                return render_template("edit_student.html", student=cleaned), 400

        return render_template("edit_student.html", student=dict(student))

    @app.route("/students/<int:student_id>/delete", methods=["POST"])
    def remove_student(student_id):
        """Delete a student record via POST request."""
        student = get_student_by_id(student_id, db_path=db_path)
        if not student:
            flash("Student record not found.", "warning")
            return redirect(url_for("list_students"))

        delete_student(student_id, db_path=db_path)
        flash(
            f"Deleted record for '{student['full_name']}' ({student['roll_number']}).",
            "info",
        )
        return redirect(url_for("list_students"))

    @app.route("/students/seed", methods=["POST"])
    def seed_demo_data():
        """Load sample student records for quick demonstration."""
        inserted = seed_sample_students(db_path=db_path)
        if inserted > 0:
            flash(f"Loaded {inserted} sample student records!", "success")
        else:
            flash("Sample records are already present in the database.", "info")
        return redirect(request.referrer or url_for("index"))

    @app.route("/students/export")
    def export_students_csv():
        """Export filtered or all student records as a downloadable CSV file."""
        search = request.args.get("search", "").strip()
        department = request.args.get("department", "").strip()
        semester = request.args.get("semester", "").strip()
        status = request.args.get("status", "").strip()

        students = get_all_students(
            search=search or None,
            department=department or None,
            semester=semester or None,
            status=status or None,
            db_path=db_path,
        )

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(
            [
                "ID",
                "Roll Number",
                "Full Name",
                "Email",
                "Phone",
                "Date of Birth",
                "Gender",
                "Department",
                "Semester",
                "CGPA",
                "Address",
                "Status",
            ]
        )
        for s in students:
            writer.writerow(
                [
                    s["id"],
                    s["roll_number"],
                    s["full_name"],
                    s["email"],
                    s["phone"],
                    s["dob"],
                    s["gender"],
                    s["department"],
                    s["semester"],
                    f"{s['cgpa']:.2f}",
                    s["address"],
                    s["status"],
                ]
            )

        return Response(
            output.getvalue(),
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=students_export.csv"},
        )

    @app.route("/api/students")
    def api_students():
        """Simple JSON API endpoint returning student records."""
        search = request.args.get("search", "").strip()
        students = get_all_students(search=search or None, db_path=db_path)
        return jsonify([dict(row) for row in students])

    @app.errorhandler(404)
    def page_not_found(error):
        """Render custom 404 page."""
        return render_template("404.html"), 404

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
