from flask import Blueprint, render_template
from flask_login import login_required
from sqlalchemy import func

from app.models import db
from app.models.employee import Employee
from app.models.user import User

home_bp = Blueprint("home", __name__)


@home_bp.route("/")
@home_bp.route("/home")
@login_required
def home():
    total_employees = db.session.query(func.count(Employee.id)).scalar() or 0
    total_departments = db.session.query(func.count(func.distinct(Employee.department))).scalar() or 0
    avg_salary = db.session.query(func.avg(Employee.salary)).scalar() or 0
    total_users = db.session.query(func.count(User.id)).scalar() or 0

    recent_employees = Employee.query.order_by(Employee.date_joined.desc()).limit(5).all()

    return render_template(
        "home.html",
        total_employees=total_employees,
        total_departments=total_departments,
        avg_salary=avg_salary,
        total_users=total_users,
        recent_employees=recent_employees,
    )
