"""Фабрика приложения АгроЛаб."""
import os
from pathlib import Path

from flask import Flask

from . import db, web

DEFAULT_SECRET_KEY = "dev-only-change-me"  # noqa: S105 — значение отвергается вне разработки


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", DEFAULT_SECRET_KEY),
        DATABASE=os.environ.get("AGROLAB_DB", str(Path(app.instance_path) / "agrolab.db")),
        SEED_DEMO=True,
    )
    if test_config:
        app.config.update(test_config)
    if app.config["SECRET_KEY"] == DEFAULT_SECRET_KEY and not (app.testing or app.debug):
        raise RuntimeError(
            "Задайте переменную окружения SECRET_KEY (или запускайте с --debug для разработки)"
        )
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    app.register_blueprint(web.bp)
    return app
