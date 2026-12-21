from datetime import date

import pytest

from app.policies import StudentPolicy, TeacherPolicy
from app.validators import BookingError, parse_date, validate_period, validate_purpose

TODAY = date(2027, 1, 10)


@pytest.mark.parametrize("raw", ["2027-01-12", " 2027-01-12 "])
def test_parse_date_accepts_iso(raw):
    assert parse_date(raw, "Дата") == date(2027, 1, 12)


@pytest.mark.parametrize(
    "raw", ["", None, "12.01.2027", "2027-13-01", "2027-02-30", "abc", "2027/01/12"]
)
def test_parse_date_rejects_garbage(raw):
    with pytest.raises(BookingError):
        parse_date(raw, "Дата")


@pytest.mark.xfail(strict=True, reason="BUG: принимаются нестандартные форматы дат")
@pytest.mark.parametrize("raw", ["20270112", "2027-W02-2"])
def test_parse_date_rejects_non_gost_formats(raw):
    """Допустим только формат ГГГГ-ММ-ДД (FR-09, текст формы)."""
    with pytest.raises(BookingError):
        parse_date(raw, "Дата")


@pytest.mark.parametrize("purpose", ["12345", "а" * 200, "  Анализ почвы  "])
def test_purpose_valid_boundaries(purpose):
    assert validate_purpose(purpose) == purpose.strip()


@pytest.mark.parametrize("purpose", [None, "", "    ", "1234", "  123  ", "а" * 201])
def test_purpose_invalid(purpose):
    with pytest.raises(BookingError):
        validate_purpose(purpose)


def test_period_end_before_start():
    with pytest.raises(BookingError, match="раньше"):
        validate_period(date(2027, 1, 12), date(2027, 1, 11), TODAY, TeacherPolicy())


def test_period_start_in_past():
    with pytest.raises(BookingError, match="прошлом"):
        validate_period(date(2027, 1, 9), date(2027, 1, 9), TODAY, TeacherPolicy())


def test_period_teacher_may_start_today():
    validate_period(TODAY, TODAY, TODAY, TeacherPolicy())


def test_period_student_cannot_start_today():
    with pytest.raises(BookingError):
        validate_period(TODAY, TODAY, TODAY, StudentPolicy())
