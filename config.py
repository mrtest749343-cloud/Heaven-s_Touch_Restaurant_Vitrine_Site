"""
config.py — Constantes et configuration de l'application Heaven's Touch.

Toutes les valeurs sensibles (identifiants, URL de base de données, clé secrète)
sont lues depuis les variables d'environnement (fichier .env en local,
dashboard Vercel en production). Rien de sensible n'est écrit en dur ici.
"""

import os
from dotenv import load_dotenv

# Charge le fichier .env s'il existe (utile en local ; ignoré en prod,
# Vercel injecte directement les variables d'environnement du dashboard).
load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# --- Base de données Postgres (Neon) -----------------------------------
DATABASE_URL = os.environ.get("DATABASE_URL")

# --- Clé secrète Flask (sessions, cookies signés) -----------------------
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

# --- Emails (SMTP Gmail) -------------------------------------------------
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = os.environ.get("SMTP_USER")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD")

# --- Fichiers Excel (contenu éditable, versionné dans Git) --------------
DATABASE_DIR = os.path.join(BASE_DIR, "database")
RECIPES_XLSX = os.path.join(DATABASE_DIR, "recipes.xlsx")
PLATES_XLSX = os.path.join(DATABASE_DIR, "plates.xlsx")
SCHEDULES_XLSX = os.path.join(DATABASE_DIR, "schedules.xlsx")
CONTACT_XLSX = os.path.join(DATABASE_DIR, "contact.xlsx")

# --- Règles métier du restaurant -----------------------------------------
MAX_TABLES = 40
MAX_SEATS = 120
BOOKING_SLOT_MINUTES = 30  # granularité des créneaux de réservation

# --- Environnement ---------------------------------------------------------
FLASK_ENV = os.environ.get("FLASK_ENV", "production")
DEBUG = FLASK_ENV == "development"
