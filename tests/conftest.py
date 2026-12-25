"""Shared test setup. Each test gets its own empty database."""
import pytest

from app import create_app

TOKEN = "test-token"


class Browser:
    """A small helper that acts like one person using the site."""

    def __init__(self, app):
        self.client = app.test_client()

    def get(self, url):
        return self.client.get(url, follow_redirects=True)

    def post(self, url, **data):
        with self.client.session_transaction() as session:
            session["csrf_token"] = TOKEN
        return self.client.post(
            url, data={"csrf_token": TOKEN, **data}, follow_redirects=True
        )

    def login(self, username, password):
        return self.post("/login", username=username, password=password)

    def submit_complaint(self, **changes):
        data = {
            "room_number": "A-101",
            "category": "Water",
            "description": "Tap is leaking",
            "priority": "High",
        }
        data.update(changes)
        return self.post("/complaints/new", **data)


@pytest.fixture
def app(tmp_path):
    return create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test",
            "DATABASE": str(tmp_path / "test.db"),
            "ADMIN_USERNAME": "admin",
            "ADMIN_PASSWORD": "admin-pass",
            "SEED_SAMPLE_DATA": False,
        }
    )


@pytest.fixture
def visitor(app):
    return Browser(app)


@pytest.fixture
def make_student(app):
    def make(username):
        browser = Browser(app)
        browser.post(
            "/register", full_name=username, username=username, password="student-pass"
        )
        browser.login(username, "student-pass")
        return browser

    return make


@pytest.fixture
def student(make_student):
    return make_student("ali")


@pytest.fixture
def admin(app):
    browser = Browser(app)
    browser.login("admin", "admin-pass")
    return browser


@pytest.fixture
def complaints(app):
    """Read the complaints table directly."""
    from app.db import get_db

    def read():
        with app.app_context():
            rows = get_db().execute("SELECT * FROM complaints ORDER BY id").fetchall()
            return [dict(row) for row in rows]

    return read
