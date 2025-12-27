from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import check_password_hash, generate_password_hash
from models import User, Company, db
from utils import login_required

auth_bp = Blueprint('auth', __name__, url_prefix='')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """用户登录"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            flash('请输入用户名和密码', 'danger')
            return render_template('customer/login.html')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
            flash(f'欢迎回来，{user.username}！', 'success')
            
            # 根据角色跳转
            if user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            else:
                return redirect(url_for('customer.index'))
        else:
            flash('用户名或密码错误', 'danger')
    
    return render_template('customer/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """用户注册"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        company_id = request.form.get('company_id')
        
        if not username or not email or not password:
            flash('请填写所有必填项', 'danger')
            companies = Company.query.all()
            return render_template('customer/register.html', companies=companies)
        
        # 检查用户名和邮箱是否已存在
        if User.query.filter_by(username=username).first():
            flash('用户名已存在', 'danger')
            companies = Company.query.all()
            return render_template('customer/register.html', companies=companies)
        
        if User.query.filter_by(email=email).first():
            flash('邮箱已被注册', 'danger')
            companies = Company.query.all()
            return render_template('customer/register.html', companies=companies)
        
        # 创建新用户
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role='customer',
            company_id=int(company_id) if company_id else None
        )
        
        db.session.add(user)
        db.session.commit()
        
        flash('注册成功！请登录', 'success')
        return redirect(url_for('auth.login'))
    
    companies = Company.query.all()
    return render_template('customer/register.html', companies=companies)

@auth_bp.route('/logout')
@login_required
def logout():
    """用户登出"""
    session.clear()
    flash('已成功登出', 'info')
    return redirect(url_for('customer.index'))

