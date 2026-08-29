"""
routes/api_routes.py — Petits endpoints JSON consommés en AJAX par
static/js/booking.js pour vérifier la disponibilité des créneaux en
temps réel, sans recharger la page.
"""

from datetime import datetime

from flask import Blueprint, request, jsonify

from models.booking_model import get_available_slots, get_slot_usage
import config

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/slots")
def slots():
    """
    GET /api/slots?date=YYYY-MM-DD
    Retourne la liste des créneaux disponibles pour une date, avec pour
    chacun le nombre de places restantes et si des tables sont encore libres.
    """
    date_str = request.args.get("date", "")
    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"error": "Paramètre 'date' invalide (format attendu: YYYY-MM-DD)."}), 400

    available = get_available_slots(date_obj)
    result = []
    for slot in available:
        seats_used, tables_used = get_slot_usage(date_obj, slot)
        result.append(
            {
                "time_slot": slot,
                "seats_remaining": max(config.MAX_SEATS - seats_used, 0),
                "tables_remaining": max(config.MAX_TABLES - tables_used, 0),
                "full": tables_used >= config.MAX_TABLES or seats_used >= config.MAX_SEATS,
            }
        )

    return jsonify({"date": date_str, "slots": result})
