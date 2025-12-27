from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import Product, Order, OrderItem, Company, User, db
from utils import login_required
from decimal import Decimal
from datetime import datetime

customer_bp = Blueprint('customer', __name__, url_prefix='')

@customer_bp.route('/')
def index():
    """产品列表页面"""
    category = request.args.get('category', 'all')
    products_query = Product.query.filter_by(available=True)
    
    if category != 'all':
        products_query = products_query.filter_by(category=category)
    
    products = products_query.all()
    categories = ['all', 'coffee', 'tea', 'snack']
    
    return render_template('customer/index.html', products=products, categories=categories, current_category=category)

@customer_bp.route('/add_to_cart', methods=['POST'])
@login_required
def add_to_cart():
    """添加到购物车"""
    product_id = request.form.get('product_id')
    quantity = int(request.form.get('quantity', 1))
    
    if 'cart' not in session:
        session['cart'] = {}
    
    cart = session['cart']
    product_id_str = str(product_id)
    
    if product_id_str in cart:
        cart[product_id_str] += quantity
    else:
        cart[product_id_str] = quantity
    
    session['cart'] = cart
    flash('已添加到购物车', 'success')
    return redirect(url_for('customer.index'))

@customer_bp.route('/cart')
@login_required
def cart():
    """购物车页面"""
    cart = session.get('cart', {})
    cart_items = []
    total = Decimal('0.00')
    
    for product_id_str, quantity in cart.items():
        product = Product.query.get(int(product_id_str))
        if product and product.available:
            subtotal = Decimal(str(product.price)) * quantity
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal
            })
            total += subtotal
    
    return render_template('customer/cart.html', cart_items=cart_items, total=total)

@customer_bp.route('/cart/update', methods=['POST'])
@login_required
def update_cart():
    """更新购物车"""
    product_id = request.form.get('product_id')
    quantity = int(request.form.get('quantity', 0))
    
    cart = session.get('cart', {})
    product_id_str = str(product_id)
    
    if quantity <= 0:
        cart.pop(product_id_str, None)
    else:
        cart[product_id_str] = quantity
    
    session['cart'] = cart
    flash('购物车已更新', 'success')
    return redirect(url_for('customer.cart'))

@customer_bp.route('/cart/checkout', methods=['POST'])
@login_required
def checkout():
    """提交订单"""
    cart = session.get('cart', {})
    
    if not cart:
        flash('购物车为空', 'warning')
        return redirect(url_for('customer.cart'))
    
    user = User.query.get(session['user_id'])
    if not user.company_id:
        flash('请先选择所属企业', 'warning')
        return redirect(url_for('customer.cart'))
    
    # 创建订单
    total_amount = Decimal('0.00')
    order_items_data = []
    
    for product_id_str, quantity in cart.items():
        product = Product.query.get(int(product_id_str))
        if product and product.available:
            price = Decimal(str(product.price))
            subtotal = price * quantity
            total_amount += subtotal
            
            order_items_data.append({
                'product_id': product.id,
                'quantity': quantity,
                'price': price,
                'subtotal': subtotal
            })
    
    if not order_items_data:
        flash('购物车中没有有效商品', 'warning')
        return redirect(url_for('customer.cart'))
    
    # 创建订单
    company = Company.query.get(user.company_id)
    order = Order(
        user_id=user.id,
        company_id=user.company_id,
        total_amount=total_amount,
        status='pending',
        delivery_address=company.address,
        payment_status='unpaid'
    )
    
    db.session.add(order)
    db.session.flush()  # 获取order.id
    
    # 创建订单项
    for item_data in order_items_data:
        order_item = OrderItem(
            order_id=order.id,
            product_id=item_data['product_id'],
            quantity=item_data['quantity'],
            price=item_data['price'],
            subtotal=item_data['subtotal']
        )
        db.session.add(order_item)
    
    db.session.commit()
    
    # 清空购物车
    session['cart'] = {}
    
    flash('订单提交成功！', 'success')
    return redirect(url_for('customer.order_detail', order_id=order.id))

@customer_bp.route('/orders')
@login_required
def orders():
    """我的订单列表"""
    user_id = session['user_id']
    orders_list = Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).all()
    
    return render_template('customer/orders.html', orders=orders_list)

@customer_bp.route('/orders/<int:order_id>')
@login_required
def order_detail(order_id):
    """订单详情"""
    user_id = session['user_id']
    order = Order.query.filter_by(id=order_id, user_id=user_id).first_or_404()
    
    return render_template('customer/order_detail.html', order=order)

