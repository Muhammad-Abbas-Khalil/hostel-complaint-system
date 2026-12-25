"""SQLite connection, tables, admin account and sample data."""
import sqlite3

from flask import current_app, g
from werkzeug.security import generate_password_hash

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'student'
);
CREATE TABLE IF NOT EXISTS complaints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES users (id),
    room_number TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    priority TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Pending',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

SAMPLE_COMPLAINTS = [
    ("A-101", "Electricity", "Ceiling fan stops after a few minutes.", "High", "Pending"),
    ("A-114", "Water", "No hot water in the second floor washroom.", "High", "In Progress"),
    ("B-203", "Internet", "Wi-Fi signal drops every evening.", "Medium", "Pending"),
    ("B-210", "Furniture", "Study chair has a broken leg.", "Low", "Resolved"),
    ("C-305", "Water", "Tap keeps leaking.", "Medium", "Resolved"),
]


def get_db():
    """Open one database connection per request."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db():
    db = get_db()
    db.executescript(SCHEMA)
    create_admin(db)
    if current_app.config["SEED_SAMPLE_DATA"]:
        add_sample_data(db)
    db.commit()


def create_admin(db):
    """Create the admin from environment variables, or update its password."""
    username = current_app.config["ADMIN_USERNAME"]
    password = current_app.config["ADMIN_PASSWORD"]
    if not username or not password:
        current_app.logger.warning(
            "ADMIN_USERNAME or ADMIN_PASSWORD is not set, so no admin was created."
        )
        return
    db.execute(
        """INSERT INTO users (full_name, username, password_hash, role)
           VALUES ('Hostel Admin', ?, ?, 'admin')
           ON CONFLICT (username) DO UPDATE
           SET password_hash = excluded.password_hash, role = 'admin'""",
        (username, generate_password_hash(password)),
    )


def add_sample_data(db):
    """Fill an empty database so the dashboard has something to show."""
    if db.execute("SELECT 1 FROM complaints LIMIT 1").fetchone():
        return
    # "!" is not a valid password hash, so nobody can log in as this user.
    db.execute(
        """INSERT OR IGNORE INTO users (full_name, username, password_hash)
           VALUES ('Sample Student', 'sample.student', '!')"""
    )
    student = db.execute(
        "SELECT id FROM users WHERE username = 'sample.student'"
    ).fetchone()
    db.executemany(
        """INSERT INTO complaints
           (student_id, room_number, category, description, priority, status)
           VALUES (?, ?, ?, ?, ?, ?)""",
        [(student["id"], *row) for row in SAMPLE_COMPLAINTS],
    )
