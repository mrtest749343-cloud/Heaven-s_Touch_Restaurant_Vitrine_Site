"""
app.py — Point d'entrée de l'application Flask "Heaven's Touch".

Placé à la racine du projet, ce fichier est détecté automatiquement par
Vercel (aucune restructuration ni configuration de routing supplémentaire
n'est nécessaire) : l'app devient une unique Vercel Function.
"""

from flask import Flask
from flask_login import LoginManager

import config
from models.accounts_model import get_account_by_id, User
from routes.main_routes import main_bp
from routes.auth_routes import auth_bp
from routes.booking_routes import booking_bp
from routes.api_routes import api_bp


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = config.SECRET_KEY
    app.config["DEBUG"] = config.DEBUG

    # --- Flask-Login ------------------------------------------------------
    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Veuillez vous connecter pour accéder à cette page."
    login_manager.login_message_category = "error"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        row = get_account_by_id(int(user_id))
        return User.from_row(row)

    # --- Blueprints ---------------------------------------------------------
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(booking_bp)
    app.register_blueprint(api_bp)

    # --- Variables globales disponibles dans tous les templates -------------
    @app.context_processor
    def inject_globals():
        from datetime import date
        from models.excel_store import get_contact

        return {
            "current_year": date.today().year,
            "restaurant_name": "Heaven's Touch",
            "site_contact": get_contact(),
        }

    return app


app = create_app()

if __name__ == "__main__":
    # Lancement local uniquement (python app.py). En production, Vercel
    # importe directement l'objet `app` ci-dessus — ce bloc n'est pas exécuté.
    app.run(debug=config.DEBUG, host="127.0.0.1", port=5000)
