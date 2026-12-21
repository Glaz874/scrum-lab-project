"""Проверка вводимых данных заявки."""
from datetime import date


class BookingError(Exception):
    """Нарушено бизнес-правило заявки; текст показывается пользователю."""


def parse_date(value: str | None, field: str) -> date:
    try:
        return date.fromisoformat((value or "").strip())
    except ValueError:
        raise BookingError(f"{field}: введите дату в формате ГГГГ-ММ-ДД") from None


def validate_purpose(purpose: str | None) -> str:
    purpose = (purpose or "").strip()
    if len(purpose) < 5:
        raise BookingError("Цель заявки должна быть не короче 5 символов")
    if len(purpose) > 200:
        raise BookingError("Цель заявки должна быть не длиннее 200 символов")
    return purpose


def validate_period(start: date, end: date, today: date) -> None:
    if end < start:
        raise BookingError("Дата окончания не может быть раньше даты начала")
    if start < today:
        raise BookingError("Дата начала не может быть в прошлом")
