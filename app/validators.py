"""Проверка вводимых данных заявки."""
from datetime import date, timedelta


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


def validate_period(start: date, end: date, today: date, role: str) -> None:
    if end < start:
        raise BookingError("Дата окончания не может быть раньше даты начала")
    if start < today:
        raise BookingError("Дата начала не может быть в прошлом")
    days = (end - start).days + 1
    if role == "student":
        if days > 3:
            raise BookingError("Студент может бронировать не более 3 дней")
        if start < today + timedelta(days=1):
            raise BookingError("Студент подаёт заявку не позднее чем за 1 день до начала")
    elif role == "teacher":
        if days > 14:
            raise BookingError("Преподаватель может бронировать не более 14 дней")
    elif role == "lab_assistant":
        if days > 30:
            raise BookingError("Лаборант может бронировать не более 30 дней")
