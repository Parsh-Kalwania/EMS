from functools import wraps

from flask import abort
from flask_login import current_user


def admin_required(view_func):
    """Restrict a view to authenticated users with the admin role.

    Must be combined with @login_required (or used after it) so an
    anonymous user gets redirected to the login page instead of a bare 403.
    """

    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            abort(401)
        if not current_user.is_admin:
            abort(403)
        return view_func(*args, **kwargs)

    return wrapped
