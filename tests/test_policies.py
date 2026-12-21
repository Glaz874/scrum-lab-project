from datetime import date, timedelta

import pytest

from app.policies import LabAssistantPolicy, StudentPolicy, TeacherPolicy, policy_for
from app.validators import BookingError, validate_period

TODAY = date(2027, 1, 10)


@pytest.mark.parametrize(
    ("role", "limit"), [("student", 3), ("teacher", 14), ("lab_assistant", 30)]
)
def test_max_days_boundary(role, limit):
    policy = policy_for(role)
    start = TODAY + timedelta(days=2)
    validate_period(start, start + timedelta(days=limit - 1), TODAY, policy)  # ровно лимит
    with pytest.raises(BookingError):
        validate_period(start, start + timedelta(days=limit), TODAY, policy)  # лимит + 1


def test_student_lead_one_day():
    validate_period(TODAY + timedelta(days=1), TODAY + timedelta(days=1), TODAY, StudentPolicy())


def test_policy_titles_and_defaults():
    assert StudentPolicy().min_lead_days == 1
    assert TeacherPolicy().min_lead_days == 0
    assert LabAssistantPolicy().max_days == 30


def test_unknown_role_has_no_policy():
    with pytest.raises(KeyError):
        policy_for("аспирант")
