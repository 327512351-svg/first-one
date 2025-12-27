from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///coffee_shop.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/images'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# 确保上传目录存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# 导入db对象（从models模块）
from models import db

# 初始化db对象
db.init_app(app)

# 导入模型（需要在db初始化后）
from models import User, Company, Product, Order, OrderItem

# 导入路由
from routes.auth import auth_bp
from routes.customer import customer_bp
from routes.admin import admin_bp

# 注册蓝图
app.register_blueprint(auth_bp)
app.register_blueprint(customer_bp)
app.register_blueprint(admin_bp)

def init_db():
    """初始化数据库和测试数据"""
    db.create_all()
    
    # 初始化测试数据
    if Company.query.count() == 0:
        # 创建示例企业
        company1 = Company(name='科技大厦A座', address='北京市朝阳区科技路1号', contact_phone='010-12345678')
        company2 = Company(name='创新中心B座', address='北京市海淀区创新街2号', contact_phone='010-87654321')
        db.session.add(company1)
        db.session.add(company2)
        db.session.commit()
        
        # 创建管理员账户
        from werkzeug.security import generate_password_hash
        admin = User(
            username='admin',
            email='admin@coffee.com',
            password_hash=generate_password_hash('admin123'),
            role='admin',
            company_id=company1.id
        )
        db.session.add(admin)
        db.session.commit()
        
        # 创建示例产品
        products = [
            Product(name='美式咖啡', description='经典美式咖啡，浓郁香醇', price=25.00, category='coffee', available=True),
            Product(name='拿铁', description='意式拿铁，奶香浓郁', price=30.00, category='coffee', available=True),
            Product(name='卡布奇诺', description='经典卡布奇诺，奶泡丰富', price=28.00, category='coffee', available=True),
            Product(name='摩卡', description='巧克力摩卡，甜蜜香浓', price=32.00, category='coffee', available=True),
            Product(name='绿茶', description='清香绿茶，健康养生', price=20.00, category='tea', available=True),
            Product(name='红茶', description='醇厚红茶，温暖舒适', price=20.00, category='tea', available=True),
            Product(name='三明治', description='新鲜三明治，营养丰富', price=18.00, category='snack', available=True),
            Product(name='蛋糕', description='精致蛋糕，甜蜜享受', price=35.00, category='snack', available=True),
        ]
        for product in products:
            db.session.add(product)
        db.session.commit()
        print("数据库初始化完成！")
        print("管理员账户: admin / admin123")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        init_db()
    app.run(debug=True, host='0.0.0.0', port=5001)

