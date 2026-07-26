from flask import Blueprint, render_template
from flask_login import login_required
from sqlalchemy import func

from app.models import db
from app.models.employee import Employee

department_bp = Blueprint("department", __name__)


@department_bp.route("/department")
@login_required
def departmentHome():
    rows = (
        db.session.query(
            Employee.department,
            func.count(Employee.id).label("headcount"),
            func.avg(Employee.salary).label("avg_salary"),
        )
        .group_by(Employee.department)
        .order_by(Employee.department)
        .all()
    )

    return render_template("department.html", departments=rows)
