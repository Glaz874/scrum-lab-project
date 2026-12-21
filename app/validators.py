"""Проверка вводимых данных заявки."""
import re
from datetime import date, timedelta

from .policies import BookingPolicy


class BookingError(Exception):
    """Нарушено бизнес-правило заявки; текст показывается пользователю."""


PURPOSE_MIN_LENGTH = 5
PURPOSE_MAX_LENGTH = 200
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


def parse_date(value: str | None, field: str) -> date:
    raw = (value or "").strip()
    try:
        if not DATE_RE.fullmatch(raw):
            raise ValueError(raw)
        return date.fromisoformat(raw)
    except ValueError:
        raise BookingError(f"{field}: введите дату в формате ГГГГ-ММ-ДД") from None


def validate_purpose(purpose: str | None) -> str:
    purpose = (purpose or "").strip()
    if len(purpose) < PURPOSE_MIN_LENGTH:
        raise BookingError(f"Цель заявки должна быть не короче {PURPOSE_MIN_LENGTH} символов")
    if len(purpose) > PURPOSE_MAX_LENGTH:
        raise BookingError(f"Цель заявки должна быть не длиннее {PURPOSE_MAX_LENGTH} символов")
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
