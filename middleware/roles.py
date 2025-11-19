from functools import wraps
from flask import session, redirect, url_for, render_template



def role_required(role):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if session.get("role") != role:
                return render_template('403.html'), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator
