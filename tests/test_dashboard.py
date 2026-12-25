from app.dashboard import count_complaints


def test_counts_by_status_and_category():
    rows = [
        {"status": "Pending", "category": "Water"},
        {"status": "Pending", "category": "Internet"},
        {"status": "Resolved", "category": "Water"},
    ]
    by_status, by_category = count_complaints(rows)
    assert by_status == {"Pending": 2, "In Progress": 0, "Resolved": 1}
    assert by_category == {
        "Electricity": 0,
        "Water": 2,
        "Internet": 1,
        "Furniture": 0,
        "Cleaning": 0,
    }


def test_dashboard_total_depends_on_role(make_student, admin):
    make_student("ali").submit_complaint()
    sara = make_student("sara")
    sara.submit_complaint()
    assert b"Your complaints: 1 in total" in sara.get("/").data
    assert b"All hostel complaints: 2 in total" in admin.get("/").data
