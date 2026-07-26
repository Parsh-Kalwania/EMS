from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from app.models import db
from app.models.user import User
from app.forms.auth_forms import RegisterForm, LoginForm
from app.utils.decorators import admin_required

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("home.home"))

    form = RegisterForm()

    if form.validate_on_submit():
        existing = User.query.filter_by(email=form.email.data.lower().strip()).first()

        if existing:
            flash("An account with that email already exists.", "danger")
            return render_template("auth/register.html", form=form)

        # The very first account created on a fresh install becomes admin
        # automatically so there's always someone who can manage the system.
        is_first_user = User.query.count() == 0

        user = User(
            name=form.name.data.strip(),
            email=form.email.data.lower().strip(),
            role=User.ROLE_ADMIN if is_first_user else User.ROLE_EMPLOYEE,
        )
        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        login_user(user)

        if is_first_user:
            flash("Welcome! Your account was created as the system admin.", "success")
        else:
            flash("Account created. Welcome aboard!", "success")

        return redirect(url_for("home.home"))

    return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("home.home"))

    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower().strip()).first()

        if user is None or not user.check_password(form.password.data):
            flash("Invalid email or password.", "danger")
            return render_template("auth/login.html", form=form)

        if not user.is_active_account:
            flash("This account has been deactivated.", "danger")
            return render_template("auth/login.html", form=form)

        login_user(user, remember=form.remember.data)
        flash(f"Welcome back, {user.name.split(' ')[0]}!", "success")

        next_page = request.args.get("next")
        if next_page and next_page.startswith("/"):
            return redirect(next_page)
        return redirect(url_for("home.home"))

    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You've been signed out.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/users")
@login_required
@admin_required
def manage_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template("auth/users.html", users=users)


@auth_bp.route("/users/<int:user_id>/toggle-role", methods=["POST"])
@login_required
@admin_required
def toggle_role(user_id):
    user = User.query.get_or_404(user_id)

    if user.id == current_user.id:
        flash("You can't change your own role.", "warning")
        return redirect(url_for("auth.manage_users"))

    user.role = User.ROLE_EMPLOYEE if user.is_admin else User.ROLE_ADMIN
    db.session.commit()
    flash(f"{user.name} is now {'an admin' if user.is_admin else 'an employee'}.", "success")
    return redirect(url_for("auth.manage_users"))


@auth_bp.route("/users/<int:user_id>/toggle-active", methods=["POST"])
@login_required
@admin_required
def toggle_active(user_id):
    user = User.query.get_or_404(user_id)

    if user.id == current_user.id:
        flash("You can't deactivate your own account.", "warning")
        return redirect(url_for("auth.manage_users"))

    user.is_active_account = not user.is_active_account
    db.session.commit()
    flash(f"{user.name}'s account has been {'reactivated' if user.is_active_account else 'deactivated'}.", "success")
    return redirect(url_for("auth.manage_users"))
