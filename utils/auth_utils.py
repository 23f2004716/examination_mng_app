from functools import wraps
from flask import session, redirect, url_for, flash
from models.models import UserRole

def login_required(f):
    @wraps(f)
    def decorated_func(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access")
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_func


def role_required(role):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please login to access', 'warnimg')
                return redirect(url_for('auth.login'))
            
            stored_role = session.get('role')
            required_role = (
                role.value if isinstance(role, UserRole) else role
            )
            
            if str(stored_role).lower() != str(required_role).lower():
                flash('You need permision to access', 'danger')
                return redirect(url_for('auth.login'))
            return f(*args, **kwargs)
        return wrapper
    return decorator

def admin_required(f):
    @wraps(f)
    def decorated_func(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access', 'error')
            return redirect(url_for('auth.login'))
        
        if session.get('role') != UserRole.ADMIN.value:
            flash('Admin access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_func


def examiner_required(f):
    @wraps(f)
    def decorated_func(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access.', 'error')
            return redirect(url_for('auth.login'))

        if session.get('role') != UserRole.EXAMINER.value:
            flash('Examiner access required.', 'danger')
            return redirect(url_for('auth.login'))

        return f(*args, **kwargs)

    return decorated_func

def student_required(f):
    @wraps(f)
    def decorated_func(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access.', 'error')
            return redirect(url_for('auth.login'))

        if session.get('role') != UserRole.STUDENT.value:
            flash('Student access required.', 'danger')
            return redirect(url_for('auth.login'))

        return f(*args, **kwargs)

    return decorated_func
