from flask import Flask
from .models.database import init_db


def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config["SECRET_KEY"] = "family-tracker-secret-2024"
    app.config["DATABASE"] = "instance/family_tracker.db"

    with app.app_context():
        init_db(app)

    from .routes.transactions import transactions_bp
    from .routes.dashboard import dashboard_bp
    from .routes.members import members_bp
    from .routes.budgets import budgets_bp

    app.register_blueprint(transactions_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(members_bp)
    app.register_blueprint(budgets_bp)

    return app

