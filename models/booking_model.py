"""
models/booking_model.py

Logique de réservation : génération des créneaux à partir des horaires,
vérification de la capacité du restaurant (40 tables / 120 places),
création et annulation des réservations. Toutes les données de
réservation vivent dans la table Postgres `bookings`.
"""

from datetime import datetime, timedelta

import config
from models.db import get_connection
from models.excel_store import get_schedules

# Jours en français dans l'ordre attendu par datetime.strftime("%A") (locale
# indépendante : on mappe nous-mêmes pour éviter les soucis de locale système).
_WEEKDAY_FR = {
    0: "Lundi",
    1: "Mardi",
    2: "Mercredi",
    3: "Jeudi",
    4: "Vendredi",
    5: "Samedi",
    6: "Dimanche",
}


def _schedule_for_date(date_obj):
    """Retourne la ligne d'horaire (dict) correspondant au jour de la semaine de date_obj."""
    day_name = _WEEKDAY_FR[date_obj.weekday()]
    for row in get_schedules():
        if str(row.get("day", "")).strip().lower() == day_name.lower():
            return row
    return None


def get_available_slots(date_obj):
    """
    Génère la liste des créneaux (chaînes "HH:MM") disponibles pour une date
    donnée, à partir des horaires d'ouverture définis dans schedules.xlsx.
    Retourne une liste vide si le restaurant est fermé ce jour-là.
    """
    schedule = _schedule_for_date(date_obj)
    if not schedule:
        return []

    opening = str(schedule.get("opening_hour", "")).strip()
    closing = str(schedule.get("closing_hour", "")).strip()
    if not opening or not closing:
        return []  # Fermé (note = "Fermé", heures vides)

    try:
        start = datetime.strptime(opening, "%H:%M")
        end = datetime.strptime(closing, "%H:%M")
    except ValueError:
        return []

    slots = []
    current = start
    step = timedelta(minutes=config.BOOKING_SLOT_MINUTES)
    while current < end:
        slots.append(current.strftime("%H:%M"))
        current += step
    return slots


def get_slot_usage(date_obj, time_slot):
    """Retourne (places_réservées, tables_utilisées) pour un créneau donné."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COALESCE(SUM(nb_guests), 0) AS seats,
                       COUNT(*) AS tables
                FROM bookings
                WHERE date = %s AND time_slot = %s AND status = 'confirmed'
                """,
                (date_obj, time_slot),
            )
            row = cur.fetchone()
            return row["seats"], row["tables"]


def _next_free_table_ref(date_obj, time_slot):
    """Trouve le premier numéro de table (1 à MAX_TABLES) libre sur ce créneau."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT table_ref FROM bookings
                WHERE date = %s AND time_slot = %s AND status = 'confirmed'
                """,
                (date_obj, time_slot),
            )
            used = {row["table_ref"] for row in cur.fetchall()}
    for n in range(1, config.MAX_TABLES + 1):
        ref = f"T{n}"
        if ref not in used:
            return ref
    return None


def can_book(date_obj, time_slot, nb_guests):
    """Vérifie si une réservation de nb_guests personnes est possible sur ce créneau."""
    seats_used, tables_used = get_slot_usage(date_obj, time_slot)
    if seats_used + nb_guests > config.MAX_SEATS:
        return False, "Capacité maximale de places atteinte pour ce créneau."
    if tables_used >= config.MAX_TABLES:
        return False, "Toutes les tables sont déjà réservées pour ce créneau."
    return True, None


def create_booking(full_name, email, phone, date_obj, time_slot, nb_guests, account_id=None):
    """
    Crée une réservation si la capacité le permet. Retourne (booking, erreur) —
    booking est None si la réservation a été refusée, auquel cas erreur
    contient le message explicatif.
    """
    ok, error = can_book(date_obj, time_slot, nb_guests)
    if not ok:
        return None, error

    table_ref = _next_free_table_ref(date_obj, time_slot)
    if table_ref is None:
        return None, "Toutes les tables sont déjà réservées pour ce créneau."

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO bookings
                    (account_id, full_name, email, phone, date, time_slot,
                     nb_guests, table_ref, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'confirmed')
                RETURNING *
                """,
                (account_id, full_name, email, phone, date_obj, time_slot, nb_guests, table_ref),
            )
            booking = cur.fetchone()
            conn.commit()
            return booking, None


def get_bookings_for_account(account_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT * FROM bookings
                WHERE account_id = %s
                ORDER BY date DESC, time_slot DESC
                """,
                (account_id,),
            )
            return cur.fetchall()


def get_booking_by_id(booking_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM bookings WHERE id = %s", (booking_id,))
            return cur.fetchone()


def cancel_booking(booking_id, account_id):
    """
    Annule une réservation, uniquement si elle appartient bien au compte
    demandeur. Retourne True si l'annulation a eu lieu.
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE bookings SET status = 'cancelled'
                WHERE id = %s AND account_id = %s AND status = 'confirmed'
                RETURNING *
                """,
                (booking_id, account_id),
            )
            updated = cur.fetchone()
            conn.commit()
            return updated
