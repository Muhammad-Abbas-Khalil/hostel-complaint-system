"""Module 2: students submit complaints and follow their own."""
from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from .auth import role_required
from .constants import CATEGORIES, PRIORITIES
from .db import get_db

bp = Blueprint("complaints", __name__, url_prefix="/complaints")


def validate_complaint(form):
    """Return an error message, or None when the form is valid."""
    if not form.get("room_number", "").strip():
        return "Enter your room number."
    if form.get("category") not in CATEGORIES:
        return "Choose an issue type from the list."
    if form.get("priority") not in PRIORITIES:
        return "Choose a priority from the list."
    if not form.get("description", "").strip():
        return "Describe the problem."
    if len(form["description"].strip()) < 10:
        return "Write at least 10 characters in the description."
    return None


@bp.get("/")
@role_required("student")
def my_complaints():
    rows = (
        get_db()
        .execute(
            "SELECT * FROM complaints WHERE student_id = ? ORDER BY id DESC",
            (g.user["id"],),
        )
        .fetchall()
    )
    return render_template("my_complaints.html", complaints=rows)


@bp.route("/new", methods=["GET", "POST"])
@role_required("student")
def new_complaint():
    if request.method == "POST":
        error = validate_complaint(request.form)
        if error is None:
            db = get_db()
            # The status is left out: the database starts it as Pending.
            db.execute(
                """INSERT INTO complaints
                   (student_id, room_number, category, description, priority)
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    g.user["id"],
                    request.form["room_number"].strip().upper(),
                    request.form["category"],
                    request.form["description"].strip(),
                    request.form["priority"],
                ),
            )
            db.commit()
            flash("Complaint submitted.", "success")
            return redirect(url_for("complaints.my_complaints"))
        flash(error, "error")
    return render_template("new_complaint.html")
