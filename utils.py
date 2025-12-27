from functools import wraps
from flask import session, redirect, url_for, flash

def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """管理员权限验证装饰器"""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        from models import User
        user = User.query.get(session['user_id'])
        if not user or user.role != 'admin':
            flash('需要管理员权限', 'danger')
            return redirect(url_for('customer.index'))
        return f(*args, **kwargs)
    return decorated_function

