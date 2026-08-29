"""
routes/auth_routes.py — Inscription, connexion et déconnexion des clients.
Utilise Flask-Login pour la gestion de session et bcrypt (via
models/accounts_model.py) pour le hachage des mots de passe.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

from models.accounts_model import create_account, get_account_by_email, verify_password, User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        surname = request.form.get("surname", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        password_confirm = request.form.get("password_confirm", "")

        if not all([name, surname, email, password]):
            flash("Veuillez remplir tous les champs.", "error")
            return render_template("register.html")

        if password != password_confirm:
            flash("Les mots de passe ne correspondent pas.", "error")
            return render_template("register.html")

        if len(password) < 8:
            flash("Le mot de passe doit contenir au moins 8 caractères.", "error")
            return render_template("register.html")

        if get_account_by_email(email):
            flash("Un compte existe déjà avec cet email.", "error")
            return render_template("register.html")

        account = create_account(name, surname, email, password)
        if not account:
            flash("Impossible de créer le compte. Veuillez réessayer.", "error")
            return render_template("register.html")

        login_user(User.from_row(get_account_by_email(email)))
        flash("Bienvenue chez Heaven's Touch !", "success")
        return redirect(url_for("main.index"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        account = get_account_by_email(email)
        if account and verify_password(password, account["password_hash"]):
            login_user(User.from_row(account))
            flash("Connexion réussie.", "success")
            next_url = request.args.get("next")
            return redirect(next_url or url_for("main.index"))

        flash("Email ou mot de passe incorrect.", "error")
        return render_template("login.html")

    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Vous avez été déconnecté.", "success")
    return redirect(url_for("main.index"))
