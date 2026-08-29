"""
routes/main_routes.py — Pages publiques du site : accueil, recettes, plats.
Le contenu affiché provient des fichiers Excel (models/excel_store.py),
lus en lecture seule.
"""

from flask import Blueprint, render_template

from models.excel_store import get_recipes, get_plates, get_schedules

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    # Le contact est déjà injecté globalement (voir app.py: site_contact)
    plates_preview = get_plates()[:3]
    return render_template("index.html", schedules=get_schedules(), plates_preview=plates_preview)


@main_bp.route("/recettes")
def recipes():
    items = get_recipes()
    # Transforme la chaîne "ingredients" (séparée par virgules) en liste
    # pour un affichage propre côté template.
    for item in items:
        raw = item.get("ingredients", "")
        item["ingredients_list"] = [i.strip() for i in str(raw).split(",") if i.strip()]
    return render_template("recipes.html", recipes=items)


@main_bp.route("/plats")
def plates():
    items = get_plates()
    return render_template("plates.html", plates=items)
