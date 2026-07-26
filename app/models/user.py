from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app.models import db


class User(db.Model, UserMixin):
    """Account used to sign in to the system.

    Kept separate from Employee (the HR record) on purpose: not every
    Employee needs a login, and not every login (e.g. an admin/HR user)
    needs to correspond to an Employee row.
    """

    __tablename__ = "users"

    ROLE_ADMIN = "admin"
    ROLE_EMPLOYEE = "employee"
    ROLES = (ROLE_ADMIN, ROLE_EMPLOYEE)

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(120), nullable=False)

    email = db.Column(db.String(120), unique=True, nullable=False, index=True)

    password_hash = db.Column(db.String(255), nullable=False)

    role = db.Column(db.String(20), nullable=False, default=ROLE_EMPLOYEE)

    is_active_account = db.Column(db.Boolean, nullable=False, default=True)

    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    # Optional link to an Employee record, so an employee's own login can be
    # tied back to their HR record (used for future "my profile" style pages).
    employee_id = db.Column(db.Integer, db.ForeignKey("employees.id"), nullable=True)

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    @property
    def is_admin(self):
        return self.role == self.ROLE_ADMIN

    # flask-login uses this to decide whether a session is allowed to stay
    # logged in; we key it off our own is_active_account flag.
    @property
    def is_active(self):
        return self.is_active_account

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"
