"""
models/excel_store.py

Couche de lecture générique pour les fichiers .xlsx qui servent de contenu
éditable au site (recettes, plats, horaires, contact).

Important : en production (Vercel), le filesystem du déploiement est en
lecture seule (hors /tmp, éphémère). Ce module ne fait donc QUE de la
lecture — toute mise à jour de contenu doit passer par une édition locale
des .xlsx suivie d'un `git push` (voir README.md).
"""

from openpyxl import load_workbook

import config


def read_all(xlsx_path):
    """
    Lit un fichier .xlsx (première feuille) et retourne son contenu sous
    forme de liste de dictionnaires, une entrée par ligne de données
    (la première ligne du fichier est traitée comme l'en-tête).
    """
    wb = load_workbook(xlsx_path, data_only=True, read_only=True)
    ws = wb.active

    rows = ws.iter_rows(values_only=True)
    headers = next(rows, None)
    if not headers:
        return []

    results = []
    for raw_row in rows:
        # Ignore les lignes complètement vides (ex: lignes de fin de feuille)
        if raw_row is None or all(cell is None for cell in raw_row):
            continue
        entry = {}
        for header, value in zip(headers, raw_row):
            if header is None:
                continue
            entry[str(header)] = value if value is not None else ""
        results.append(entry)

    wb.close()
    return results


def get_recipes():
    return read_all(config.RECIPES_XLSX)


def get_plates():
    return read_all(config.PLATES_XLSX)


def get_schedules():
    return read_all(config.SCHEDULES_XLSX)


def get_contact():
    """Retourne le contenu de contact.xlsx sous forme de dict {label: value}."""
    rows = read_all(config.CONTACT_XLSX)
    return {row.get("label"): row.get("value") for row in rows if row.get("label")}
