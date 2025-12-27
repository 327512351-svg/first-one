from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import Product, Order, Company, db
from utils import admin_required
from werkzeug.utils import secure_filename
import os
from decimal import Decimal
from datetime import datetime

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/')
@admin_required
def dashboard():
    """管理后台首页"""
    total_orders = Order.query.count()
    pending_orders = Order.query.filter_by(status='pending').count()
    total_products = Product.query.count()
    total_companies = Company.query.count()
    
    # 最近订单
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    
    stats = {
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'total_products': total_products,
        'total_companies': total_companies
    }
    
    return render_template('admin/dashboard.html', stats=stats, recent_orders=recent_orders)

@admin_bp.route('/products')
@admin_required
def products():
    """产品管理列表"""
    products_list = Product.query.order_by(Product.created_at.desc()).all()
    return render_template('admin/products.html', products=products_list)

@admin_bp.route('/products/new', methods=['GET', 'POST'])
@admin_required
def new_product():
    """添加产品"""
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        price = request.form.get('price')
        category = request.form.get('category')
        available = request.form.get('available') == 'on'
        
        if not name or not price:
            flash('请填写产品名称和价格', 'danger')
            return render_template('admin/product_form.html')
        
        # 处理图片上传
        image_url = None
        if 'image' in request.files:
            file = request.files['image']
            if file.filename:
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                filename = f"{timestamp}_{filename}"
                filepath = os.path.join('static/images', filename)
                file.save(filepath)
                image_url = f'/static/images/{filename}'
        
        product = Product(
            name=name,
            description=description,
            price=Decimal(price),
            category=category,
            available=available,
            image_url=image_url
        )
        
        db.session.add(product)
        db.session.commit()
        
        flash('产品添加成功', 'success')
        return redirect(url_for('admin.products'))
    
    return render_template('admin/product_form.html')

@admin_bp.route('/products/<int:product_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_product(product_id):
    """编辑产品"""
    product = Product.query.get_or_404(product_id)
    
    if request.method == 'POST':
        product.name = request.form.get('name')
        product.description = request.form.get('description')
        product.price = Decimal(request.form.get('price'))
        product.category = request.form.get('category')
        product.available = request.form.get('available') == 'on'
        
        # 处理图片上传
        if 'image' in request.files:
            file = request.files['image']
            if file.filename:
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                filename = f"{timestamp}_{filename}"
                filepath = os.path.join('static/images', filename)
                file.save(filepath)
                product.image_url = f'/static/images/{filename}'
        
        db.session.commit()
        flash('产品更新成功', 'success')
        return redirect(url_for('admin.products'))
    
    return render_template('admin/product_form.html', product=product)

@admin_bp.route('/products/<int:product_id>/delete', methods=['POST'])
@admin_required
def delete_product(product_id):
    """删除产品"""
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash('产品删除成功', 'success')
    return redirect(url_for('admin.products'))

@admin_bp.route('/orders')
@admin_required
def orders():
    """订单管理列表"""
    status_filter = request.args.get('status', 'all')
    orders_query = Order.query
    
    if status_filter != 'all':
        orders_query = orders_query.filter_by(status=status_filter)
    
    orders_list = orders_query.order_by(Order.created_at.desc()).all()
    
    statuses = ['all', 'pending', 'confirmed', 'preparing', 'delivering', 'completed', 'cancelled']
    
    return render_template('admin/orders.html', orders=orders_list, statuses=statuses, current_status=status_filter)

@admin_bp.route('/orders/<int:order_id>')
@admin_required
def order_detail(order_id):
    """订单详情"""
    order = Order.query.get_or_404(order_id)
    return render_template('admin/order_detail.html', order=order)

@admin_bp.route('/orders/<int:order_id>/update_status', methods=['POST'])
@admin_required
def update_order_status(order_id):
    """更新订单状态"""
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status')
    
    if new_status in ['pending', 'confirmed', 'preparing', 'delivering', 'completed', 'cancelled']:
        order.status = new_status
        order.updated_at = datetime.utcnow()
        db.session.commit()
        flash('订单状态已更新', 'success')
    else:
        flash('无效的订单状态', 'danger')
    
    return redirect(url_for('admin.order_detail', order_id=order_id))

@admin_bp.route('/companies')
@admin_required
def companies():
    """企业管理"""
    companies_list = Company.query.order_by(Company.created_at.desc()).all()
    return render_template('admin/companies.html', companies=companies_list)

@admin_bp.route('/companies/new', methods=['POST'])
@admin_required
def new_company():
    """创建企业"""
    name = request.form.get('name')
    address = request.form.get('address')
    contact_phone = request.form.get('contact_phone')
    
    if not name or not address:
        flash('请填写企业名称和地址', 'danger')
        return redirect(url_for('admin.companies'))
    
    company = Company(
        name=name,
        address=address,
        contact_phone=contact_phone
    )
    
    db.session.add(company)
    db.session.commit()
    
    flash('企业添加成功', 'success')
    return redirect(url_for('admin.companies'))

