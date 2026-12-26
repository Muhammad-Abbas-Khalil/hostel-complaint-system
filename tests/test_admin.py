def test_admin_sees_all_complaints(make_student, admin):
    make_student("ali").submit_complaint(description="Fan problem")
    make_student("sara").submit_complaint(description="Wi-Fi problem")
    page = admin.get("/admin/complaints")
    assert b"Fan problem" in page.data
    assert b"Wi-Fi problem" in page.data


def test_status_moves_one_step_at_a_time(student, admin, complaints):
    student.submit_complaint()
    admin.post("/admin/complaints/1/status", status="In Progress")
    assert complaints()[0]["status"] == "In Progress"
    admin.post("/admin/complaints/1/status", status="Resolved")
    assert complaints()[0]["status"] == "Resolved"


def test_status_cannot_skip_a_step(student, admin, complaints):
    student.submit_complaint()
    admin.post("/admin/complaints/1/status", status="Resolved")
    assert complaints()[0]["status"] == "Pending"


def test_student_cannot_use_admin_pages(student, complaints):
    student.submit_complaint()
    assert student.get("/admin/complaints").status_code == 403
    response = student.post("/admin/complaints/1/status", status="In Progress")
    assert response.status_code == 403
    assert complaints()[0]["status"] == "Pending"


def test_admin_sees_submission_date(student, admin, complaints):
    student.submit_complaint()
    date = complaints()[0]["created_at"][:10]
    assert date.encode() in admin.get("/admin/complaints").data


def test_admin_can_filter_by_category(student, admin):
    student.submit_complaint(category="Water", description="Tap is leaking")
    student.submit_complaint(category="Internet", description="Wi-Fi is down")
    page = admin.get("/admin/complaints?category=Water")
    assert b"Tap is leaking" in page.data
    assert b"Wi-Fi is down" not in page.data
