from flask import Blueprint, request, redirect, url_for, render_template, flash, current_app
from flask_login import login_required

from app.models import db
from app.models.employee import Employee
from app.utils.decorators import admin_required

employee_bp = Blueprint("employee", __name__)

# Columns a user is allowed to sort by, mapped to the actual model column.
SORTABLE_COLUMNS = {
    "name": Employee.name,
    "email": Employee.email,
    "department": Employee.department,
    "salary": Employee.salary,
    "date_joined": Employee.date_joined,
}


@employee_bp.route("/employee/list")
@login_required
def employee_list():
    # --- read query params -------------------------------------------------
    search = request.args.get("q", "", type=str).strip()
    department = request.args.get("department", "", type=str).strip()
    sort = request.args.get("sort", "name", type=str)
    order = request.args.get("order", "asc", type=str)
    page = request.args.get("page", 1, type=int)

    if sort not in SORTABLE_COLUMNS:
        sort = "name"
    if order not in ("asc", "desc"):
        order = "asc"

    # --- build query: filter -> search -> sort -----------------------------
    query = Employee.query

    if department:
        query = query.filter(Employee.department == department)

    if search:
        like = f"%{search}%"
        query = query.filter(
            db.or_(Employee.name.ilike(like), Employee.email.ilike(like))
        )

    sort_column = SORTABLE_COLUMNS[sort]
    sort_column = sort_column.desc() if order == "desc" else sort_column.asc()
    query = query.order_by(sort_column)

    # --- paginate ------------------------------------------------------------
    per_page = current_app.config.get("EMPLOYEES_PER_PAGE", 8)
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    # For the department filter dropdown
    departments = [
        row[0]
        for row in db.session.query(Employee.department).distinct().order_by(Employee.department).all()
    ]

    return render_template(
        "employee.html",
        employees=pagination.items,
        pagination=pagination,
        departments=departments,
        search=search,
        selected_department=department,
        sort=sort,
        order=order,
    )


@employee_bp.route("/employee/add", methods=["POST", "GET"])
@login_required
@admin_required
def employeeAdd():

    if request.method == "POST":

        employee = Employee(
            name=request.form["name"].strip(),
            email=request.form["email"].strip().lower(),
            salary=request.form["salary"],
            department=request.form["department"].strip(),
        )

        db.session.add(employee)
        db.session.commit()

        flash(f"{employee.name} was added.", "success")
        return redirect(url_for("employee.employee_list"))

    return render_template("add_employee.html")


@employee_bp.route("/employee/employeeDetail/<int:id>", methods=["GET"])
@login_required
def employeeDetail(id):
    employee = Employee.query.get_or_404(id)
    return render_template("employee_detail.html", employee=employee)


@employee_bp.route("/employee/employeeUpdate/<int:id>", methods=["POST", "GET"])
@login_required
@admin_required
def employeeUpdate(id):

    employee = Employee.query.get_or_404(id)

    if request.method == "POST":

        employee.name = request.form["name"].strip()
        employee.email = request.form["email"].strip().lower()
        employee.salary = request.form["salary"]
        employee.department = request.form["department"].strip()

        db.session.commit()

        flash(f"{employee.name} was updated.", "success")
        return redirect(url_for("employee.employee_list"))

    return render_template("update_employee.html", employee=employee)


@employee_bp.route("/employee/employeeDelete/<int:id>", methods=["POST"])
@login_required
@admin_required
def employeeDelete(id):

    employee = Employee.query.get_or_404(id)

    db.session.delete(employee)
    db.session.commit()

    flash(f"{employee.name} was removed.", "info")
    return redirect(url_for("employee.employee_list"))
