from app import create_app


def test_login_page_opens(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "t.db")})
    response = app.test_client().get("/login")
    assert response.status_code == 200
    assert "АгроЛаб".encode() in response.data
