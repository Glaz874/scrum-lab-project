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


def list_equipment(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return conn.execute(
        "SELECT e.id, e.name, e.inventory_number, e.status, e.description,"
        " l.name AS lab_name, l.room AS lab_room"
        " FROM equipment e JOIN labs l ON l.id = e.lab_id ORDER BY e.name"
    ).fetchall()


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


def insert_booking(conn, user_id, equipment_id, start: str, end: str, purpose: str, created_at):
    cur = conn.execute(
        "INSERT INTO bookings (user_id, equipment_id, start_date, end_date, purpose, created_at)"
        " VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, equipment_id, start, end, purpose, created_at),
    )
    return cur.lastrowid
