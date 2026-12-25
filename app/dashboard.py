"""Module 4: complaint counts by status and by category."""
from flask import Blueprint, g, render_template

from .auth import login_required
from .constants import CATEGORIES, STATUSES
from .db import get_db

bp = Blueprint("dashboard", __name__)


def count_complaints(rows):
    """Count rows by status and category, keeping zeros for empty groups."""
    by_status = {status: 0 for status in STATUSES}
    by_category = {category: 0 for category in CATEGORIES}
    for row in rows:
        by_status[row["status"]] += 1
        by_category[row["category"]] += 1
    return by_status, by_category


@bp.get("/")
@login_required
def index():
    db = get_db()
    if g.user["role"] == "admin":
        rows = db.execute("SELECT status, category FROM complaints").fetchall()
    else:
        rows = db.execute(
            "SELECT status, category FROM complaints WHERE student_id = ?",
            (g.user["id"],),
        ).fetchall()
    by_status, by_category = count_complaints(rows)
    return render_template(
        "dashboard.html",
        by_status=by_status,
        by_category=by_category,
        total=len(rows),
    )
