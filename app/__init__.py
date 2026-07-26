from datetime import datetime, timezone

from flask import Flask
from config import Config

from app.routes.employee import employee_bp
from app.routes.department import department_bp
from app.routes.home import home_bp
from app.routes.auth import auth_bp

from app.models import db
from app.models.user import User

from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf import CSRFProtect

migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()


def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)

    # initialize database
    db.init_app(app)

    # flask migrate
    migrate.init_app(app, db)

    # authentication
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please sign in to continue."
    login_manager.login_message_category = "info"

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # CSRF protection for all POST forms
    csrf.init_app(app)

    app.register_blueprint(home_bp)
    app.register_blueprint(employee_bp)
    app.register_blueprint(department_bp)
    app.register_blueprint(auth_bp)

    @app.context_processor
    def inject_globals():
        return {"app_name": app.config.get("APP_NAME"), "current_year": datetime.now(timezone.utc).year}

    @app.errorhandler(403)
    def forbidden(e):
        from flask import render_template
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        from flask import render_template
        return render_template("errors/404.html"), 404

    return app
