"""Проверка вводимых данных заявки."""
from datetime import date, timedelta

from .policies import BookingPolicy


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


def validate_period(start: date, end: date, today: date, policy: BookingPolicy) -> None:
    if end < start:
        raise BookingError("Дата окончания не может быть раньше даты начала")
    if start < today:
        raise BookingError("Дата начала не может быть в прошлом")
    days = (end - start).days + 1
    if days > policy.max_days:
        raise BookingError(f"{policy.title} может бронировать не более {policy.max_days} дн.")
    if start < today + timedelta(days=policy.min_lead_days):
        raise BookingError(
            f"{policy.title} подаёт заявку не позднее чем за {policy.min_lead_days} дн. до начала"
        )
