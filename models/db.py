"""
models/db.py

Petit utilitaire partagé pour ouvrir une connexion à la base Postgres
distante (Neon) depuis accounts_model.py et booking_model.py.

Chaque appel ouvre une connexion courte, adaptée au modèle "une fonction
serverless par requête" de Vercel (pas de pool persistant entre invocations).
"""

import psycopg

import config


def get_connection():
    if not config.DATABASE_URL:
        raise RuntimeError(
            "DATABASE_URL n'est pas définie. Configurez-la dans .env (local) "
            "ou dans les variables d'environnement du projet Vercel (production)."
        )
    return psycopg.connect(config.DATABASE_URL, row_factory=psycopg.rows.dict_row)
