def test_health_page_works(visitor):
    response = visitor.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"
    assert "version" in response.json


def test_dashboard_needs_login(visitor):
    assert b"<h1>Log in</h1>" in visitor.get("/").data


def test_student_can_register_and_login(student):
    assert b"<h1>Dashboard</h1>" in student.get("/").data


def test_wrong_password_is_rejected(visitor):
    assert b"Wrong username or password" in visitor.login("admin", "wrong").data


def test_short_password_is_rejected(visitor):
    page = visitor.post("/register", full_name="Sara", username="sara", password="123")
    assert b"at least 8 characters" in page.data


def test_username_must_be_unique(student, visitor):
    page = visitor.post(
        "/register", full_name="Ali", username="ali", password="another-pass"
    )
    assert b"already taken" in page.data


def test_form_without_token_is_rejected(visitor):
    response = visitor.client.post("/login", data={"username": "admin"})
    assert response.status_code == 400
