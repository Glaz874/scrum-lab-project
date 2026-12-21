"""Бизнес-правила заявок на оборудование."""
import sqlite3
from datetime import date, datetime

from . import repository
from .models import ACTIVE_STATUSES, APPROVED, AVAILABLE, CANCELLED, PENDING, User
from .policies import policy_for
from .validators import BookingError, parse_date, validate_period, validate_purpose


def _format(d: str) -> str:
    return date.fromisoformat(d).strftime("%d.%m.%Y")


class BookingService:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def create(self, user: User, equipment_id, start_raw, end_raw, purpose_raw, today=None) -> int:
        today = today or date.today()
        equipment = repository.get_equipment(self.conn, equipment_id)
        if equipment is None:
            raise BookingError("Прибор не найден")
        if equipment["status"] != AVAILABLE:
            raise BookingError("Прибор на ремонте, заявка невозможна")
        start = parse_date(start_raw, "Дата начала")
        end = parse_date(end_raw, "Дата окончания")
        purpose = validate_purpose(purpose_raw)
        validate_period(start, end, today, policy_for(user.role))

        self.conn.execute("BEGIN IMMEDIATE")
        try:
            conflict = repository.find_conflict(
                self.conn, equipment["id"], start.isoformat(), end.isoformat()
            )
            if conflict is not None:
                raise BookingError(
                    f"Прибор занят с {_format(conflict['start_date'])}"
                    f" по {_format(conflict['end_date'])}"
                )
            booking_id = repository.insert_booking(
                self.conn,
                user.id,
                equipment["id"],
                start.isoformat(),
                end.isoformat(),
                purpose,
                datetime.now().isoformat(timespec="seconds"),
            )
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise
        return booking_id

    def cancel(self, user: User, booking_id) -> None:
        booking = repository.get_booking(self.conn, booking_id)
        if booking is None:
            raise BookingError("Заявка не найдена")
        if booking["user_id"] != user.id and not user.is_lab_assistant:
            raise BookingError("Нельзя отменить чужую заявку")
        if booking["status"] not in ACTIVE_STATUSES:
            raise BookingError("Эту заявку уже нельзя отменить")
        repository.update_booking_status(self.conn, booking["id"], CANCELLED)
        self.conn.commit()

    def approve(self, booking_id) -> None:
        booking = repository.get_booking(self.conn, booking_id)
        if booking is None:
            raise BookingError("Заявка не найдена")
        if booking["status"] != PENDING:
            raise BookingError("Заявка уже обработана")
        conflict = repository.find_approved_conflict(
            self.conn,
            booking["id"],
            booking["equipment_id"],
            booking["start_date"],
            booking["end_date"],
        )
        if conflict is not None:
            raise BookingError("Период пересекается с уже одобренной заявкой")
        repository.update_booking_status(self.conn, booking["id"], APPROVED)
        self.conn.commit()

    def reject(self, booking_id, reason_raw) -> None:
        reason = (reason_raw or "").strip()
        if not reason:
            raise BookingError("Укажите причину отклонения")
        booking = repository.get_booking(self.conn, booking_id)
        if booking is None:
            raise BookingError("Заявка не найдена")
        if booking["status"] != PENDING:
            raise BookingError("Заявка уже обработана")
        repository.reject_booking(self.conn, booking["id"], reason)
        self.conn.commit()
