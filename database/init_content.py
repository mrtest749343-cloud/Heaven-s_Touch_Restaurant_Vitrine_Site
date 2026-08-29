"""
database/init_content.py

Génère les fichiers .xlsx qui servent de "CMS léger" pour le contenu du site
(recettes, plats, horaires, contact). Ce script s'exécute UNE FOIS en local ;
son résultat (les fichiers .xlsx) est ensuite versionné dans Git et publié
via `git push`. Il ne s'exécute jamais en production (le filesystem
serverless de Vercel est en lecture seule).

Relancer ce script écrase les fichiers existants avec des données de
démonstration fraîches — à utiliser uniquement pour (re)initialiser le
contenu, pas pour l'éditer au quotidien (préférez ouvrir les .xlsx
directement dans Excel/LibreOffice pour les modifications courantes).
"""

import os
import sys

from openpyxl import Workbook

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def build_recipes():
    wb = Workbook()
    ws = wb.active
    ws.title = "Recipes"
    ws.append(["name", "description", "ingredients", "image"])

    demo_rows = [
        (
            "Poulet braisé à la sauce Heaven's",
            "Poulet fermier mijoté lentement dans une sauce tomate épicée, "
            "relevée d'herbes fraîches et d'un soupçon de piment doux.",
            "poulet fermier, tomates, oignons, ail, gingembre, piment doux, thym",
            "images/recipes/placeholder_recipe_1.jpg",
        ),
        (
            "Riz sauté aux crevettes",
            "Riz parfumé sauté au wok avec crevettes fraîches, légumes croquants "
            "et une touche de sauce soja maison.",
            "riz, crevettes, carottes, petits pois, oignons verts, sauce soja",
            "images/recipes/placeholder_recipe_2.jpg",
        ),
        (
            "Tarte tropicale aux fruits",
            "Pâte sablée maison garnie d'une crème légère et de fruits "
            "tropicaux de saison.",
            "farine, beurre, oeufs, crème pâtissière, mangue, ananas, fruit de la passion",
            "images/recipes/placeholder_recipe_3.jpg",
        ),
        (
            "Soupe de légumes du jardin",
            "Une soupe réconfortante à base de légumes frais, mijotée avec "
            "des épices douces.",
            "carottes, courgettes, pommes de terre, oignons, bouillon de légumes, épices",
            "images/recipes/placeholder_recipe_4.jpg",
        ),
    ]
    for row in demo_rows:
        ws.append(row)

    _autosize(ws)
    wb.save(os.path.join(BASE_DIR, "recipes.xlsx"))
    print("recipes.xlsx généré.")


def build_plates():
    wb = Workbook()
    ws = wb.active
    ws.title = "Plates"
    ws.append(["name", "description", "image"])

    demo_rows = [
        (
            "Filet de bar grillé",
            "Filet de bar grillé, purée de patate douce et légumes de saison.",
            "images/plates/placeholder_plate_1.jpg",
        ),
        (
            "Brochettes d'agneau",
            "Brochettes d'agneau marinées aux épices, servies avec riz basmati.",
            "images/plates/placeholder_plate_2.jpg",
        ),
        (
            "Risotto aux champignons",
            "Risotto crémeux aux champignons de saison et parmesan affiné.",
            "images/plates/placeholder_plate_3.jpg",
        ),
        (
            "Assiette végétarienne du chef",
            "Sélection de légumes rôtis, houmous maison et grains anciens.",
            "images/plates/placeholder_plate_4.jpg",
        ),
        (
            "Burger signature Heaven's Touch",
            "Pain brioché, boeuf maturé, cheddar affiné et sauce maison.",
            "images/plates/placeholder_plate_5.jpg",
        ),
        (
            "Fondant au chocolat",
            "Fondant au chocolat noir, coeur coulant et glace vanille.",
            "images/plates/placeholder_plate_6.jpg",
        ),
    ]
    for row in demo_rows:
        ws.append(row)

    _autosize(ws)
    wb.save(os.path.join(BASE_DIR, "plates.xlsx"))
    print("plates.xlsx généré.")


def build_schedules():
    wb = Workbook()
    ws = wb.active
    ws.title = "Schedules"
    ws.append(["day", "opening_hour", "closing_hour", "note"])

    demo_rows = [
        ("Lundi", "", "", "Fermé"),
        ("Mardi", "11:30", "22:00", "Service continu"),
        ("Mercredi", "11:30", "22:00", "Service continu"),
        ("Jeudi", "11:30", "22:00", "Service continu"),
        ("Vendredi", "11:30", "23:00", "Service continu"),
        ("Samedi", "12:00", "23:00", "Service continu"),
        ("Dimanche", "12:00", "21:00", "Brunch le matin"),
    ]
    for row in demo_rows:
        ws.append(row)

    _autosize(ws)
    wb.save(os.path.join(BASE_DIR, "schedules.xlsx"))
    print("schedules.xlsx généré.")


def build_contact():
    wb = Workbook()
    ws = wb.active
    ws.title = "Contact"
    ws.append(["label", "value"])

    demo_rows = [
        ("email_contact", "contact@heavenstouch-restaurant.example"),
        ("phone", "+228 00 00 00 00"),
        ("address", "12 Avenue du Goût, Lomé, Togo"),
        ("delivery_phone", "+228 00 00 00 01"),
        # Adresse réelle utilisée comme expéditeur des emails de confirmation
        ("sender_email_bookings", "mrtes@gmail.com"),
    ]
    for row in demo_rows:
        ws.append(row)

    _autosize(ws)
    wb.save(os.path.join(BASE_DIR, "contact.xlsx"))
    print("contact.xlsx généré.")


def _autosize(ws, padding=4, max_width=60):
    """Ajuste grossièrement la largeur des colonnes pour la lisibilité."""
    for col_cells in ws.columns:
        length = max((len(str(c.value)) if c.value is not None else 0) for c in col_cells)
        col_letter = col_cells[0].column_letter
        ws.column_dimensions[col_letter].width = min(length + padding, max_width)


def main():
    build_recipes()
    build_plates()
    build_schedules()
    build_contact()
    print("\nContenu de démonstration généré avec succès dans database/.")
    print("Pensez à committer ces fichiers .xlsx dans Git pour les publier.")


if __name__ == "__main__":
    sys.exit(main() or 0)
