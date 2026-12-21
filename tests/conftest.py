import pytest

from app import create_app
from app.db import get_db
from app.models import User
from app.services import BookingService

# Идентификаторы демо-пользователей из app/db.py
LAB_ID, TEACHER_ID, STUDENT_ID, STUDENT2_ID = 1, 2, 3, 4
FAR_START, FAR_END = "2099-03-10", "2099-03-12"


@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


@pytest.fixture
def conn(app):
    with app.app_context():
        yield get_db()


@pytest.fixture
def service(conn):
    return BookingService(conn)


@pytest.fixture
def student():
    return User(STUDENT_ID, "Козлов Дмитрий Витальевич", "student")


@pytest.fixture
def student2():
    return User(STUDENT2_ID, "Морозова Елена Игоревна", "student")


@pytest.fixture
def teacher():
    return User(TEACHER_ID, "Сидоров Павел Андреевич", "teacher")


@pytest.fixture
def lab():
    return User(LAB_ID, "Петрова Анна Сергеевна", "lab_assistant")


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def login(client):
    def _login(user_id):
        return client.post("/login", data={"user_id": str(user_id)})

    return _login
