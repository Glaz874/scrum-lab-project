"""Бизнес-правила заявок на оборудование."""
import sqlite3
from datetime import date, datetime

from . import repository
from .models import AVAILABLE, User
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
        validate_period(start, end, today)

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
