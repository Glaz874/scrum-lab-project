"""Веб-маршруты."""
from functools import wraps

from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from . import repository
from .db import get_db
from .models import EQUIPMENT_STATUS_TITLES, ROLE_TITLES

bp = Blueprint("web", __name__)


@bp.before_app_request
def load_user():
    user_id = session.get("user_id")
    g.user = repository.get_user(get_db(), user_id) if user_id is not None else None


@bp.app_context_processor
def inject_titles():
    return {"role_titles": ROLE_TITLES, "equipment_status_titles": EQUIPMENT_STATUS_TITLES}


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("web.login"))
        return view(*args, **kwargs)

    return wrapped


@bp.route("/login", methods=("GET", "POST"))
def login():
    db = get_db()
    if request.method == "POST":
        user = repository.get_user(db, request.form.get("user_id"))
        if user is None:
            flash("Выберите пользователя из списка", "error")
        else:
            session.clear()
            session["user_id"] = user.id
            return redirect(url_for("web.index"))
    return render_template("login.html", users=repository.list_users(db))


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("web.login"))


@bp.route("/")
@login_required
def index():
    items = repository.list_equipment(get_db())
    return render_template("index.html", equipment=items)
