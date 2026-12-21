"""Веб-маршруты."""
from datetime import date
from functools import wraps

from flask import Blueprint, abort, flash, g, redirect, render_template, request, session, url_for

from . import repository
from .db import get_db
from .models import BOOKING_STATUS_TITLES, EQUIPMENT_STATUS_TITLES, PENDING, ROLE_TITLES
from .services import BookingService, EquipmentService
from .validators import BookingError

bp = Blueprint("web", __name__)


@bp.before_app_request
def load_user():
    user_id = session.get("user_id")
    g.user = repository.get_user(get_db(), user_id) if user_id is not None else None


@bp.app_context_processor
def inject_titles():
    return {
        "role_titles": ROLE_TITLES,
        "equipment_status_titles": EQUIPMENT_STATUS_TITLES,
        "booking_status_titles": BOOKING_STATUS_TITLES,
    }


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("web.login"))
        return view(*args, **kwargs)

    return wrapped


def lab_assistant_required(view):
    """Доступ только для лаборанта: гость — на вход, остальные — 403 (ADR-005)."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("web.login"))
        if not g.user.is_lab_assistant:
            abort(403)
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
    db = get_db()
    lab_id = request.args.get("lab_id", type=int)
    status = request.args.get("status")
    items = repository.list_equipment(db, lab_id=lab_id, status=status)
    return render_template(
        "index.html",
        equipment=items,
        labs=repository.list_labs(db),
        lab_id=lab_id,
        status=status,
    )


@bp.route("/equipment/<int:equipment_id>/book", methods=("GET", "POST"))
@login_required
def book(equipment_id):
    db = get_db()
    equipment = repository.get_equipment(db, equipment_id)
    if equipment is None:
        abort(404)
    form = request.form if request.method == "POST" else {}
    if request.method == "POST":
        try:
            BookingService(db).create(
                g.user,
                equipment_id,
                form.get("start_date"),
                form.get("end_date"),
                form.get("purpose"),
            )
        except BookingError as exc:
            flash(str(exc), "error")
        else:
            flash("Заявка отправлена и ожидает согласования", "ok")
            return redirect(url_for("web.my_bookings"))
    return render_template("book.html", equipment=equipment, form=form)


@bp.route("/bookings")
@login_required
def my_bookings():
    items = repository.bookings_by_user(get_db(), g.user.id)
    return render_template("bookings.html", bookings=items)


@bp.post("/bookings/<int:booking_id>/cancel")
@login_required
def cancel_booking(booking_id):
    try:
        BookingService(get_db()).cancel(g.user, booking_id)
    except BookingError as exc:
        flash(str(exc), "error")
    else:
        flash("Заявка отменена", "ok")
    return redirect(url_for("web.my_bookings"))


@bp.route("/queue")
@lab_assistant_required
def queue():
    items = repository.bookings_by_status(get_db(), PENDING)
    return render_template("queue.html", bookings=items)


@bp.post("/bookings/<int:booking_id>/approve")
@lab_assistant_required
def approve_booking(booking_id):
    try:
        BookingService(get_db()).approve(booking_id)
    except BookingError as exc:
        flash(str(exc), "error")
    else:
        flash("Заявка одобрена", "ok")
    return redirect(url_for("web.queue"))


@bp.route("/equipment/<int:equipment_id>")
@login_required
def equipment_card(equipment_id):
    db = get_db()
    equipment = repository.get_equipment(db, equipment_id)
    if equipment is None:
        abort(404)
    busy = repository.upcoming_approved(db, equipment_id, date.today().isoformat())
    return render_template("equipment.html", equipment=equipment, busy=busy)


@bp.post("/bookings/<int:booking_id>/reject")
@lab_assistant_required
def reject_booking(booking_id):
    try:
        BookingService(get_db()).reject(booking_id, request.form.get("reason"))
    except BookingError as exc:
        flash(str(exc), "error")
    else:
        flash("Заявка отклонена", "ok")
    return redirect(url_for("web.queue"))


@bp.route("/equipment/new", methods=("GET", "POST"))
@lab_assistant_required
def new_equipment():
    db = get_db()
    if request.method == "POST":
        try:
            EquipmentService(db).add(
                request.form.get("name"),
                request.form.get("inventory_number"),
                request.form.get("lab_id"),
            )
        except BookingError as exc:
            flash(str(exc), "error")
        else:
            flash("Прибор добавлен", "ok")
            return redirect(url_for("web.index"))
    return render_template("equipment_new.html", labs=repository.list_labs(db))


@bp.post("/equipment/<int:equipment_id>/status")
@lab_assistant_required
def change_equipment_status(equipment_id):
    try:
        EquipmentService(get_db()).set_status(equipment_id, request.form.get("status"))
    except BookingError as exc:
        flash(str(exc), "error")
    else:
        flash("Состояние прибора изменено", "ok")
    return redirect(url_for("web.equipment_card", equipment_id=equipment_id))
