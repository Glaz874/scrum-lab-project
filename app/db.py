"""Подключение к SQLite, схема и демо-данные."""
import sqlite3

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('student', 'teacher', 'lab_assistant'))
);
CREATE TABLE IF NOT EXISTS labs (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    room TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS equipment (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    inventory_number TEXT NOT NULL UNIQUE,
    lab_id INTEGER NOT NULL REFERENCES labs(id),
    status TEXT NOT NULL DEFAULT 'available' CHECK (status IN ('available', 'repair')),
    description TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    equipment_id INTEGER NOT NULL REFERENCES equipment(id),
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    purpose TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'approved', 'rejected', 'cancelled')),
    reject_reason TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
"""

DEMO_USERS = [
    ("Петрова Анна Сергеевна", "lab_assistant"),
    ("Сидоров Павел Андреевич", "teacher"),
    ("Козлов Дмитрий Витальевич", "student"),
    ("Морозова Елена Игоревна", "student"),
]
DEMO_LABS = [
    ("Лаборатория почвоведения", "101"),
    ("Лаборатория агрохимии", "102"),
    ("Лаборатория растениеводства", "205"),
]
DEMO_EQUIPMENT = [
    ("Микроскоп МБС-10", "АГ-001", 1, "available", "Стереомикроскоп для анализа образцов почвы"),
    ("Бур почвенный Эдельмана", "АГ-002", 1, "available", "Отбор проб почвы до 1 м"),
    ("Весы аналитические ВЛ-224", "АГ-003", 2, "available", "Точность 0,1 мг"),
    ("Сушильный шкаф СНОЛ-3.5", "АГ-004", 2, "repair", "Сушка образцов до 300 °C"),
    ("Спектрофотометр ПЭ-5400", "АГ-005", 2, "available", "Определение содержания элементов"),
    ("Фитотрон климатический", "АГ-006", 3, "available", "Выращивание культур в заданном климате"),
]


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_exc=None) -> None:
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db(seed: bool = False) -> None:
    conn = get_db()
    conn.executescript(SCHEMA)
    if seed and conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        conn.executemany("INSERT INTO users (full_name, role) VALUES (?, ?)", DEMO_USERS)
        conn.executemany("INSERT INTO labs (name, room) VALUES (?, ?)", DEMO_LABS)
        conn.executemany(
            "INSERT INTO equipment (name, inventory_number, lab_id, status, description)"
            " VALUES (?, ?, ?, ?, ?)",
            DEMO_EQUIPMENT,
        )
    conn.commit()


def init_app(app) -> None:
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db(seed=app.config.get("SEED_DEMO", True))
