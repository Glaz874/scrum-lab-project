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
