import os

# It contains configuration things like: URL, API keys, secret key, database url
basedir = os.path.abspath(os.path.dirname(__file__))


class Config:

    # Used to sign session cookies and CSRF tokens. Override this with a real
    # secret in production via the SECRET_KEY environment variable.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

    # Falls back to a local SQLite database so the app runs out of the box.
    # Set DATABASE_URL to point at MySQL (or any other DB) in production, e.g.
    #   DATABASE_URL=mysql+pymysql://root:1234@localhost:3306/employee_db
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "sqlite:///" + os.path.join(basedir, "instance", "employee_db.sqlite3"),
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    APP_NAME = "Employee Management System"
    UPLOAD_FOLDER = "uploads"

    DEBUG = os.environ.get("FLASK_DEBUG", "1") == "1"

    # Pagination defaults used by the employee listing page
    EMPLOYEES_PER_PAGE = 8

    # Session / cookie hardening
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_DURATION = 60 * 60 * 24 * 14  # 14 days
