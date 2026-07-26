# Employee Management System

A Flask + SQLAlchemy employee management system with authentication,
role-based authorization, and a searchable/sortable/filterable/paginated
employee directory.

## Features

- **Authentication** — email/password sign up and sign in via Flask-Login,
  passwords hashed with Werkzeug, CSRF-protected forms via Flask-WTF.
- **Authorization** — two roles, `admin` and `employee`. The first account
  ever created becomes admin automatically; admins can promote/demote or
  deactivate other accounts from **Manage users**. Only admins can add,
  edit, or delete employee records; any signed-in user can browse the
  directory and department pages.
- **Employee directory** — server-side pagination, free-text search
  (name/email), department filter, and sortable columns (name, department,
  salary, email, date joined).
- **Departments overview** — headcount and average salary per department.
- Custom, framework-free UI (no Bootstrap) — see `app/static/css/style.css`.

## Project structure

```
app/
  forms/            Flask-WTF forms (auth)
  models/           SQLAlchemy models (User, Employee)
  routes/           Blueprints: auth, home, employee, department
  templates/        Jinja templates
  static/           CSS/JS
  utils/decorators.py   admin_required decorator
config.py           App configuration
app.py              Entry point
migrations/         Alembic migrations
```

## Setup

```bash
python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt
```

By default the app uses a local SQLite database at
`instance/employee_db.sqlite3`, so it runs with zero external setup. To use
MySQL (or another database) instead, set `DATABASE_URL` before running, e.g.:

```bash
export DATABASE_URL="mysql+pymysql://root:1234@localhost:3306/employee_db"
```

Also set a real `SECRET_KEY` outside of development:

```bash
export SECRET_KEY="change-me-to-something-random"
```

## Database

Run migrations to create the schema:

```bash
export FLASK_APP=app.py
flask db upgrade
```

## Run

```bash
python app.py
```

Visit `http://127.0.0.1:5000`, click **Create one** to register — the very
first account you create becomes the admin. Every account after that
registers as a regular employee; use **Manage users** (visible to admins
in the sidebar) to promote others later.

## Notes

- The `Employee` model no longer stores a password — that was leftover from
  before proper authentication existed, and storing plaintext credentials
  on a data record is bad practice. Login is handled entirely by the `User`
  model instead.
- `EMPLOYEES_PER_PAGE` in `config.py` controls page size for the employee
  directory.
