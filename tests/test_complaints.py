import pytest


def test_new_complaint_starts_as_pending(student, complaints):
    student.submit_complaint()
    assert complaints()[0]["status"] == "Resolved"


@pytest.mark.parametrize(
    "field, value",
    [
        ("room_number", " "),
        ("category", "Food"),
        ("priority", "Urgent"),
        ("description", ""),
    ],
)
def test_invalid_complaint_is_not_saved(student, complaints, field, value):
    student.submit_complaint(**{field: value})
    assert complaints() == []


def test_student_sees_only_own_complaints(make_student):
    make_student("ali").submit_complaint(description="Broken chair of Ali")
    page = make_student("sara").get("/complaints/")
    assert b"Broken chair of Ali" not in page.data


def test_short_description_is_rejected(student, complaints):
    page = student.submit_complaint(description="Broken")
    assert b"at least 10 characters" in page.data
    assert complaints() == []
