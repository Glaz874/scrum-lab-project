from datetime import date

import pytest

from app import repository
from app.services import BookingService, EquipmentService
from app.validators import BookingError

TODAY = date(2099, 1, 1)
EQ = 1  # Микроскоп МБС-10 (доступен)
REPAIR_EQ = 4  # Сушильный шкаф (на ремонте)


def book(service, user, start="2099-03-10", end="2099-03-12", eq=EQ, purpose="Анализ почвы"):
    return service.create(user, eq, start, end, purpose, today=TODAY)


def test_create_booking_success(service, conn, student):
    booking_id = book(service, student)
    row = repository.get_booking(conn, booking_id)
    assert row["status"] == "pending" and row["user_id"] == student.id


def test_create_unknown_equipment(service, student):
    with pytest.raises(BookingError, match="не найден"):
        book(service, student, eq=999)


def test_create_for_repair_equipment(service, student):
    with pytest.raises(BookingError, match="ремонте"):
        book(service, student, eq=REPAIR_EQ)


@pytest.mark.parametrize(
    ("start", "end"),
    [
        ("2099-03-10", "2099-03-12"),  # совпадает
        ("2099-03-11", "2099-03-11"),  # внутри
        ("2099-03-09", "2099-03-10"),  # пересекает начало
        ("2099-03-12", "2099-03-13"),  # пересекает конец
    ],
)
def test_overlap_rejected(service, student, teacher, start, end):
    book(service, student)
    with pytest.raises(BookingError, match="занят"):
        book(service, teacher, start=start, end=end)


@pytest.mark.parametrize(
    ("start", "end"), [("2099-03-08", "2099-03-09"), ("2099-03-13", "2099-03-14")]
)
def test_adjacent_dates_allowed(service, student, teacher, start, end):
    book(service, student)
    assert book(service, teacher, start=start, end=end)


def test_other_equipment_not_blocked(service, student, teacher):
    book(service, student)
    assert book(service, teacher, eq=2)


def test_cancelled_booking_frees_dates(service, student, teacher):
    first = book(service, student)
    service.cancel(student, first)
    assert book(service, teacher)


def test_rejected_booking_frees_dates(service, student, teacher, lab):
    first = book(service, student)
    service.reject(first, "Прибор нужен кафедре")
    assert book(service, teacher)


def test_student_limit_enforced_in_service(service, student):
    with pytest.raises(BookingError, match="не более 3"):
        book(service, student, start="2099-03-10", end="2099-03-14")


def test_cancel_by_owner_and_by_lab(service, student, student2, lab):
    b1 = book(service, student)
    b2 = book(service, student, start="2099-04-01", end="2099-04-02")
    service.cancel(student, b1)
    service.cancel(lab, b2)


def test_cancel_foreign_booking_forbidden(service, student, student2):
    booking_id = book(service, student)
    with pytest.raises(BookingError, match="чужую"):
        service.cancel(student2, booking_id)


def test_cancel_twice_forbidden(service, student):
    booking_id = book(service, student)
    service.cancel(student, booking_id)
    with pytest.raises(BookingError, match="нельзя отменить"):
        service.cancel(student, booking_id)


def test_cancel_unknown(service, student):
    with pytest.raises(BookingError, match="не найдена"):
        service.cancel(student, 12345)


def test_approve_flow_and_repeat(service, conn, student):
    booking_id = book(service, student)
    service.approve(booking_id)
    assert repository.get_booking(conn, booking_id)["status"] == "approved"
    with pytest.raises(BookingError, match="уже обработана"):
        service.approve(booking_id)


def test_approve_unknown(service):
    with pytest.raises(BookingError, match="не найдена"):
        service.approve(777)


def test_reject_requires_reason(service, student):
    booking_id = book(service, student)
    for reason in (None, "", "   "):
        with pytest.raises(BookingError, match="причину"):
            service.reject(booking_id, reason)


def test_reject_stores_reason(service, conn, student):
    booking_id = book(service, student)
    service.reject(booking_id, "  Нет допуска  ")
    row = conn.execute(
        "SELECT status, reject_reason FROM bookings WHERE id=?", (booking_id,)
    ).fetchone()
    assert (row["status"], row["reject_reason"]) == ("rejected", "Нет допуска")


def test_reject_processed_booking(service, student):
    booking_id = book(service, student)
    service.approve(booking_id)
    with pytest.raises(BookingError, match="уже обработана"):
        service.reject(booking_id, "поздно")


def test_equipment_add_and_duplicate(conn):
    svc = EquipmentService(conn)
    assert svc.add("Центрифуга", "АГ-100", 1)
    with pytest.raises(BookingError, match="уже есть"):
        svc.add("Другая", "АГ-100", 1)


@pytest.mark.parametrize(
    ("name", "inv"), [("", "АГ-1"), ("Прибор", ""), ("  ", "  "), (None, None)]
)
def test_equipment_add_requires_fields(conn, name, inv):
    with pytest.raises(BookingError, match="название и инвентарный"):
        EquipmentService(conn).add(name, inv, 1)


@pytest.mark.xfail(strict=True, reason="BUG: неверная лаборатория даёт сообщение про дубль номера")
@pytest.mark.parametrize("lab_id", [None, "abc", 9999])
def test_equipment_add_invalid_lab_gives_correct_message(conn, lab_id):
    """Некорректная лаборатория не должна маскироваться под «дубль номера»."""
    with pytest.raises(BookingError) as exc:
        EquipmentService(conn).add("Прибор", "АГ-200", lab_id)
    assert "инвентарным номером" not in str(exc.value)


def test_equipment_status_change(conn):
    svc = EquipmentService(conn)
    svc.set_status(1, "repair")
    assert repository.get_equipment(conn, 1)["status"] == "repair"
    with pytest.raises(BookingError):
        svc.set_status(1, "broken")
    with pytest.raises(BookingError):
        svc.set_status(999, "repair")


def test_unused_class_import_guard():
    assert BookingService
