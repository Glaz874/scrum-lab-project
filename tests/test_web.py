import pytest
from conftest import FAR_END, FAR_START, LAB_ID, STUDENT2_ID, STUDENT_ID, TEACHER_ID

from app import repository
from app.db import get_db

FORM = {"start_date": FAR_START, "end_date": FAR_END, "purpose": "Анализ образцов почвы"}


def text(response):
    return response.get_data(as_text=True)


@pytest.mark.parametrize("url", ["/", "/bookings", "/queue", "/equipment/1", "/equipment/1/book"])
def test_pages_require_login(client, url):
    response = client.get(url)
    assert response.status_code == 302 and "/login" in response.headers["Location"]


def test_login_logout(client, login):
    assert login(STUDENT_ID).status_code == 302
    assert "Козлов" in text(client.get("/"))
    client.post("/logout")
    assert client.get("/").status_code == 302


@pytest.mark.parametrize("bad", ["", "abc", "999", "1 OR 1=1"])
def test_login_bad_user(client, bad):
    response = client.post("/login", data={"user_id": bad})
    assert response.status_code == 200 and "Выберите пользователя" in text(response)


def test_catalog_lists_equipment(client, login):
    login(STUDENT_ID)
    page = text(client.get("/"))
    assert "Микроскоп МБС-10" in page and "на ремонте" in page


def test_catalog_filters(client, login):
    login(STUDENT_ID)
    page = text(client.get("/?lab_id=2&status=available"))
    assert "Весы" in page and "Микроскоп" not in page and "Сушильный" not in page


def test_equipment_card_and_404(client, login):
    login(STUDENT_ID)
    assert client.get("/equipment/1").status_code == 200
    assert client.get("/equipment/999").status_code == 404
    assert client.get("/equipment/999/book").status_code == 404


def test_student_forbidden_for_lab_actions(client, login):
    login(STUDENT_ID)
    assert client.get("/queue").status_code == 403
    assert client.post("/bookings/1/approve").status_code == 403
    assert client.post("/bookings/1/reject", data={"reason": "x"}).status_code == 403
    assert client.get("/equipment/new").status_code == 403
    assert client.post("/equipment/1/status", data={"status": "repair"}).status_code == 403


def test_full_flow_book_approve_cancel(client, login):
    login(STUDENT_ID)
    response = client.post("/equipment/1/book", data=FORM, follow_redirects=True)
    assert "ожидает согласования" in text(response)
    client.post("/logout")
    login(LAB_ID)
    assert "Козлов" in text(client.get("/queue"))
    assert "одобрена" in text(client.post("/bookings/1/approve", follow_redirects=True))
    assert "Новых заявок нет" in text(client.get("/queue"))
    client.post("/logout")
    login(STUDENT_ID)
    assert "одобрена" in text(client.get("/bookings"))
    assert "отменена" in text(client.post("/bookings/1/cancel", follow_redirects=True))


def test_web_overlap_message(client, login):
    login(STUDENT2_ID)
    client.post("/equipment/1/book", data=FORM)
    login(TEACHER_ID)
    response = client.post("/equipment/1/book", data=FORM, follow_redirects=True)
    assert "Прибор занят" in text(response)


def test_purpose_is_escaped(client, login):
    login(TEACHER_ID)
    xss = "<script>alert(1)</script>"
    client.post("/equipment/1/book", data={**FORM, "purpose": xss})
    page = text(client.get("/bookings"))
    assert xss not in page and "&lt;script&gt;" in page


def test_my_bookings_empty_message(client, login):
    login(STUDENT_ID)
    assert "пока нет заявок" in text(client.get("/bookings"))


@pytest.mark.xfail(strict=True, reason="BUG: заявки в одну секунду идут не от новых к старым")
def test_my_bookings_newest_first(client, login):
    login(TEACHER_ID)
    for start, end, purpose in [
        ("2099-05-01", "2099-05-02", "Первая заявка"),
        ("2099-06-01", "2099-06-02", "Вторая заявка"),
    ]:
        client.post(
            "/equipment/1/book", data={"start_date": start, "end_date": end, "purpose": purpose}
        )
    page = text(client.get("/bookings"))
    assert page.index("Вторая заявка") < page.index("Первая заявка")


def test_queue_oldest_first(client, login):
    login(TEACHER_ID)
    for start, end, purpose in [
        ("2099-05-01", "2099-05-02", "Первая заявка"),
        ("2099-06-01", "2099-06-02", "Вторая заявка"),
    ]:
        client.post(
            "/equipment/1/book", data={"start_date": start, "end_date": end, "purpose": purpose}
        )
    login(LAB_ID)
    page = text(client.get("/queue"))
    assert page.index("Первая заявка") < page.index("Вторая заявка")


def test_reject_via_web_shows_reason(client, login):
    login(STUDENT_ID)
    client.post("/equipment/1/book", data=FORM)
    login(LAB_ID)
    client.post("/bookings/1/reject", data={"reason": "Нет допуска"})
    login(STUDENT_ID)
    assert "Нет допуска" in text(client.get("/bookings"))


def test_lab_adds_equipment_and_repair_blocks_booking(client, login, app):
    login(LAB_ID)
    client.post(
        "/equipment/new", data={"name": "Центрифуга", "inventory_number": "АГ-300", "lab_id": "1"}
    )
    client.post("/equipment/1/status", data={"status": "repair"})
    login(STUDENT_ID)
    response = client.post("/equipment/1/book", data=FORM, follow_redirects=True)
    assert "ремонте" in text(response)
    with app.app_context():
        assert any(r["inventory_number"] == "АГ-300" for r in repository.list_equipment(get_db()))
