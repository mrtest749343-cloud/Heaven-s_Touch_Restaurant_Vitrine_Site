"""
routes/booking_routes.py — Formulaire de réservation, historique des
réservations du client connecté, et annulation.
"""

from datetime import datetime

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from models.booking_model import (
    get_available_slots,
    create_booking,
    get_bookings_for_account,
    cancel_booking,
)
from services.mailer import send_booking_confirmation, send_cancellation_confirmation

booking_bp = Blueprint("booking", __name__)


@booking_bp.route("/booking", methods=["GET", "POST"])
def booking():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        date_str = request.form.get("date", "").strip()
        time_slot = request.form.get("time_slot", "").strip()
        nb_guests_raw = request.form.get("nb_guests", "").strip()

        if not all([full_name, email, phone, date_str, time_slot, nb_guests_raw]):
            flash("Veuillez remplir tous les champs du formulaire.", "error")
            return redirect(url_for("booking.booking"))

        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
            nb_guests = int(nb_guests_raw)
        except ValueError:
            flash("Date ou nombre de convives invalide.", "error")
            return redirect(url_for("booking.booking"))

        if date_obj < datetime.now().date():
            flash("Impossible de réserver une date passée.", "error")
            return redirect(url_for("booking.booking"))

        if time_slot not in get_available_slots(date_obj):
            flash("Ce créneau n'est pas disponible pour la date choisie.", "error")
            return redirect(url_for("booking.booking"))

        account_id = int(current_user.id) if current_user.is_authenticated else None

        new_booking, error = create_booking(
            full_name, email, phone, date_obj, time_slot, nb_guests, account_id
        )

        if error:
            flash(error, "error")
            return redirect(url_for("booking.booking"))

        send_booking_confirmation(new_booking)
        flash("Votre réservation est confirmée ! Un email de confirmation vous a été envoyé.", "success")
        return redirect(url_for("main.index"))

    prefill = {}
    if current_user.is_authenticated:
        prefill = {
            "full_name": f"{current_user.name} {current_user.surname}",
            "email": current_user.email,
        }
    return render_template("booking.html", prefill=prefill)


@booking_bp.route("/mes-reservations")
@login_required
def my_bookings():
    bookings = get_bookings_for_account(int(current_user.id))
    return render_template("my_bookings.html", bookings=bookings)


@booking_bp.route("/booking/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel(booking_id):
    cancelled = cancel_booking(booking_id, int(current_user.id))
    if cancelled:
        send_cancellation_confirmation(cancelled)
        flash("Votre réservation a été annulée.", "success")
    else:
        flash("Réservation introuvable ou déjà annulée.", "error")
    return redirect(url_for("booking.my_bookings"))
