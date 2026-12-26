"""Module 3: the admin sees every complaint and updates its status."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from .auth import role_required
from .constants import CATEGORIES, NEXT_STATUS
from .db import get_db

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.get("/complaints")
@role_required("admin")
def all_complaints():
    # An unknown category is ignored, so the page shows everything.
    category = request.args.get("category", "")
    if category not in CATEGORIES:
        category = ""
    rows = (
        get_db()
        .execute(
            """SELECT complaints.*, users.full_name AS student_name
               FROM complaints JOIN users ON users.id = complaints.student_id
               WHERE ? = '' OR complaints.category = ?
               ORDER BY complaints.id DESC""",
            (category, category),
        )
        .fetchall()
    )
    return render_template(
        "admin_complaints.html",
        complaints=rows,
        next_status=NEXT_STATUS,
        selected=category,
    )


@bp.post("/complaints/<int:complaint_id>/status")
@role_required("admin")
def update_status(complaint_id):
    db = get_db()
    complaint = db.execute(
        "SELECT status FROM complaints WHERE id = ?", (complaint_id,)
    ).fetchone()
    if complaint is None:
        abort(404)

    new_status = request.form.get("status")
    if new_status is None or NEXT_STATUS.get(complaint["status"]) != new_status:
        flash("Status can only move Pending → In Progress → Resolved.", "error")
    else:
        db.execute(
            "UPDATE complaints SET status = ? WHERE id = ?", (new_status, complaint_id)
        )
        db.commit()
        flash(f"Complaint #{complaint_id} is now {new_status}.", "success")
    return redirect(url_for("admin.all_complaints"))
