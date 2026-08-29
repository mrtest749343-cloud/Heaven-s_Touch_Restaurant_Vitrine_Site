"""
database/init_schema.py

Crée les tables Postgres `accounts` et `bookings` sur la base distante
(Neon, ou tout autre Postgres hébergé) pointée par DATABASE_URL.

À exécuter UNE SEULE FOIS pour initialiser le schéma (ou après une mise à
jour du schéma). N'est jamais appelé automatiquement au déploiement.

Usage :
    python database/init_schema.py
"""

import os
import sys

# Permet d'exécuter le script directement (python database/init_schema.py)
# en trouvant quand même le module config.py à la racine du projet.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import psycopg  # noqa: E402
import config  # noqa: E402

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS accounts (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    surname VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS bookings (
    id SERIAL PRIMARY KEY,
    account_id INTEGER REFERENCES accounts(id) ON DELETE SET NULL,
    full_name VARCHAR(200) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(50) NOT NULL,
    date DATE NOT NULL,
    time_slot VARCHAR(5) NOT NULL,
    nb_guests INTEGER NOT NULL CHECK (nb_guests > 0),
    table_ref VARCHAR(20),
    status VARCHAR(20) NOT NULL DEFAULT 'confirmed',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_bookings_date_slot ON bookings (date, time_slot);
CREATE INDEX IF NOT EXISTS idx_bookings_account ON bookings (account_id);
"""


def main():
    if not config.DATABASE_URL:
        print("ERREUR : la variable d'environnement DATABASE_URL n'est pas définie.")
        print("Renseignez-la dans votre fichier .env (voir .env.example) puis réessayez.")
        sys.exit(1)

    print("Connexion à la base Postgres distante...")
    with psycopg.connect(config.DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(SCHEMA_SQL)
        conn.commit()

    print("Tables 'accounts' et 'bookings' créées (ou déjà existantes).")


if __name__ == "__main__":
    main()
