import pytest

from app import DEFAULT_SECRET_KEY, create_app


def test_default_secret_key_rejected_outside_debug(tmp_path):
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        create_app({"DATABASE": str(tmp_path / "a.db"), "SECRET_KEY": DEFAULT_SECRET_KEY})


def test_default_secret_key_allowed_in_debug(tmp_path):
    app = create_app(
        {"DATABASE": str(tmp_path / "b.db"), "SECRET_KEY": DEFAULT_SECRET_KEY, "DEBUG": True}
    )
    assert app.debug


def test_custom_secret_key_accepted(tmp_path):
    assert create_app({"DATABASE": str(tmp_path / "c.db"), "SECRET_KEY": "x" * 32})
