"""Доступ к данным: все SQL-запросы приложения."""
import sqlite3

from .models import User


def _user(row: sqlite3.Row | None) -> User | None:
    if row is None:
        return None
    return User(id=row["id"], full_name=row["full_name"], role=row["role"])


def list_users(conn: sqlite3.Connection) -> list[User]:
    rows = conn.execute("SELECT id, full_name, role FROM users ORDER BY full_name").fetchall()
    return [_user(r) for r in rows]


def get_user(conn: sqlite3.Connection, user_id) -> User | None:
    row = conn.execute(
        "SELECT id, full_name, role FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    return _user(row)


def list_labs(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return conn.execute("SELECT id, name, room FROM labs ORDER BY name").fetchall()


def list_equipment(conn: sqlite3.Connection, lab_id=None, status=None) -> list[sqlite3.Row]:
    query = (
        "SELECT e.id, e.name, e.inventory_number, e.status, e.description,"
        " l.name AS lab_name, l.room AS lab_room"
        " FROM equipment e JOIN labs l ON l.id = e.lab_id"
    )
    conditions, params = [], []
    if lab_id:
        conditions.append("e.lab_id = ?")
        params.append(lab_id)
    if status:
        conditions.append("e.status = ?")
        params.append(status)
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    return conn.execute(query + " ORDER BY e.name", params).fetchall()


def get_equipment(conn: sqlite3.Connection, equipment_id) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT e.id, e.name, e.inventory_number, e.status, e.description,"
        " l.name AS lab_name, l.room AS lab_room"
        " FROM equipment e JOIN labs l ON l.id = e.lab_id WHERE e.id = ?",
        (equipment_id,),
    ).fetchone()


def find_conflict(conn: sqlite3.Connection, equipment_id, start: str, end: str):
    """Первая активная заявка на прибор, пересекающаяся с периодом [start, end]."""
    return conn.execute(
        "SELECT id, start_date, end_date FROM bookings"
        " WHERE equipment_id = ? AND status IN ('pending', 'approved')"
        " AND start_date <= ? AND end_date >= ? ORDER BY start_date LIMIT 1",
        (equipment_id, end, start),
    ).fetchone()


def insert_booking(  # noqa: PLR0913, PLR0917 — осознанный остаточный долг TD-07
    conn, user_id, equipment_id, start: str, end: str, purpose: str, created_at):
    cur = conn.execute(
        "INSERT INTO bookings (user_id, equipment_id, start_date, end_date, purpose, created_at)"
        " VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, equipment_id, start, end, purpose, created_at),
    )
    return cur.lastrowid


def bookings_by_user(conn: sqlite3.Connection, user_id) -> list[sqlite3.Row]:
    return conn.execute(
        "SELECT b.id, b.start_date, b.end_date, b.purpose, b.status, b.reject_reason,"
        " e.name AS equipment_name FROM bookings b JOIN equipment e ON e.id = b.equipment_id"
        " WHERE b.user_id = ? ORDER BY b.created_at DESC, b.id DESC",
        (user_id,),
    ).fetchall()


def get_booking(conn: sqlite3.Connection, booking_id) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT id, user_id, equipment_id, start_date, end_date, status FROM bookings"
        " WHERE id = ?",
        (booking_id,),
    ).fetchone()


def update_booking_status(conn: sqlite3.Connection, booking_id, status: str) -> None:
    conn.execute("UPDATE bookings SET status = ? WHERE id = ?", (status, booking_id))


def bookings_by_status(conn: sqlite3.Connection, status: str) -> list[sqlite3.Row]:
    return conn.execute(
        "SELECT b.id, b.start_date, b.end_date, b.purpose, b.status, b.created_at,"
        " e.name AS equipment_name, u.full_name AS user_name"
        " FROM bookings b JOIN equipment e ON e.id = b.equipment_id"
        " JOIN users u ON u.id = b.user_id WHERE b.status = ? ORDER BY b.created_at",
        (status,),
    ).fetchall()


def find_approved_conflict(conn, booking_id, equipment_id, start: str, end: str):
    return conn.execute(
        "SELECT id FROM bookings WHERE equipment_id = ? AND status = 'approved' AND id != ?"
        " AND start_date <= ? AND end_date >= ? LIMIT 1",
        (equipment_id, booking_id, end, start),
    ).fetchone()


def upcoming_approved(conn: sqlite3.Connection, equipment_id, today: str) -> list[sqlite3.Row]:
    return conn.execute(
        "SELECT start_date, end_date FROM bookings"
        " WHERE equipment_id = ? AND status = 'approved' AND end_date >= ?"
        " ORDER BY start_date",
        (equipment_id, today),
    ).fetchall()


def reject_booking(conn: sqlite3.Connection, booking_id, reason: str) -> None:
    conn.execute(
        "UPDATE bookings SET status = 'rejected', reject_reason = ? WHERE id = ?",
        (reason, booking_id),
    )


def get_lab(conn: sqlite3.Connection, lab_id) -> sqlite3.Row | None:
    return conn.execute("SELECT id, name, room FROM labs WHERE id = ?", (lab_id,)).fetchone()


def insert_equipment(conn: sqlite3.Connection, name: str, inventory_number: str, lab_id) -> int:
    cur = conn.execute(
        "INSERT INTO equipment (name, inventory_number, lab_id) VALUES (?, ?, ?)",
        (name, inventory_number, lab_id),
    )
    return cur.lastrowid


def set_equipment_status(conn: sqlite3.Connection, equipment_id, status: str) -> None:
    conn.execute("UPDATE equipment SET status = ? WHERE id = ?", (status, equipment_id))
