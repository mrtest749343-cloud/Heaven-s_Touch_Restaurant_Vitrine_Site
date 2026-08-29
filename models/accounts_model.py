"""
models/accounts_model.py

CRUD des comptes clients, stockés dans la table Postgres `accounts`.
Les mots de passe ne sont jamais stockés en clair : ils sont hachés avec
bcrypt avant insertion, et vérifiés via bcrypt.checkpw à la connexion.
"""

import bcrypt
from flask_login import UserMixin

from models.db import get_connection


class User(UserMixin):
    """Wrapper léger autour d'une ligne `accounts` pour Flask-Login."""

    def __init__(self, account_row):
        self.id = str(account_row["id"])
        self.name = account_row["name"]
        self.surname = account_row["surname"]
        self.email = account_row["email"]

    @staticmethod
    def from_row(row):
        return User(row) if row else None


def _hash_password(plain_password):
    return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password, password_hash):
    return bcrypt.checkpw(plain_password.encode("utf-8"), password_hash.encode("utf-8"))


def create_account(name, surname, email, plain_password):
    """
    Crée un nouveau compte. Retourne le dict du compte créé, ou None si
    l'email existe déjà (contrainte UNIQUE en base).
    """
    password_hash = _hash_password(plain_password)
    with get_connection() as conn:
        with conn.cursor() as cur:
            try:
                cur.execute(
                    """
                    INSERT INTO accounts (name, surname, email, password_hash)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id, name, surname, email, created_at
                    """,
                    (name, surname, email.lower().strip(), password_hash),
                )
                account = cur.fetchone()
                conn.commit()
                return account
            except Exception:
                conn.rollback()
                return None


def get_account_by_email(email):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM accounts WHERE email = %s",
                (email.lower().strip(),),
            )
            return cur.fetchone()


def get_account_by_id(account_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM accounts WHERE id = %s", (account_id,))
            return cur.fetchone()
