# 办公楼咖啡点单系统

一个基于Flask的全Python Web应用，支持客户通过手机下单，咖啡店管理产品和订单。

## 功能特点

- 📱 **响应式设计**：支持手机和桌面访问
- ☕ **产品管理**：管理员可以添加、编辑、删除产品
- 🛒 **购物车功能**：客户可以将产品添加到购物车并下单
- 📦 **订单管理**：管理员可以查看和更新订单状态
- 🏢 **企业管理**：支持多个办公楼/企业
- 🔐 **用户认证**：用户注册、登录、权限管理
- 📊 **管理后台**：完整的管理后台界面

## 技术栈

- **后端框架**: Flask 3.0
- **数据库**: SQLite + SQLAlchemy ORM
- **模板引擎**: Jinja2
- **前端**: HTML + CSS + JavaScript（少量）
- **表单处理**: Flask-WTF
- **密码加密**: Werkzeug

## 安装和运行

### 1. 安装依赖

**方法一：使用pip安装（推荐）**
```bash
pip3 install -r requirements.txt
```

**方法二：如果遇到权限问题，使用用户安装**
```bash
pip3 install --user -r requirements.txt
```

**方法三：使用虚拟环境（推荐用于生产环境）**
```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 运行应用

**方法一：直接运行**
```bash
python3 app.py
```

**方法二：使用启动脚本**
```bash
chmod +x start.sh
./start.sh
```

应用将在 `http://localhost:5000` 启动

**注意**：首次运行会自动创建数据库并初始化测试数据

### 3. 初始账户

系统会自动创建以下测试数据：

**管理员账户:**
- 用户名: `admin`
- 密码: `admin123`

**示例企业:**
- 科技大厦A座
- 创新中心B座

**示例产品:**
- 美式咖啡、拿铁、卡布奇诺、摩卡
- 绿茶、红茶
- 三明治、蛋糕

## 使用说明

### 客户功能

1. **注册/登录**
   - 访问 `/register` 注册新账户
   - 访问 `/login` 登录
   - 注册时需要选择所属企业

2. **浏览产品**
   - 首页显示所有可用产品
   - 可以按分类筛选（咖啡、茶类、小食）

3. **购物车**
   - 将产品添加到购物车
   - 查看购物车内容
   - 更新商品数量
   - 提交订单

4. **订单管理**
   - 查看我的订单列表
   - 查看订单详情
   - 跟踪订单状态

### 管理后台

1. **访问管理后台**
   - 使用管理员账户登录
   - 点击导航栏中的"管理后台"

2. **产品管理** (`/admin/products`)
   - 添加新产品
   - 编辑现有产品
   - 删除产品
   - 上传产品图片

3. **订单管理** (`/admin/orders`)
   - 查看所有订单
   - 按状态筛选订单
   - 更新订单状态（待处理、已确认、制作中、配送中、已完成、已取消）

4. **企业管理** (`/admin/companies`)
   - 添加新企业
   - 查看企业列表

## 项目结构

```
.
├── app.py                 # Flask主应用
├── models.py              # 数据库模型
├── utils.py               # 工具函数（权限装饰器）
├── routes/                # 路由模块
│   ├── auth.py           # 认证路由
│   ├── customer.py       # 客户页面路由
│   └── admin.py          # 管理后台路由
├── templates/            # Jinja2模板
│   ├── base.html         # 基础模板
│   ├── customer/         # 客户端页面
│   └── admin/            # 管理后台页面
├── static/               # 静态文件
│   ├── css/             # 样式文件
│   ├── js/              # JavaScript文件
│   └── images/          # 产品图片
├── requirements.txt     # Python依赖
└── README.md            # 项目文档
```

## 数据库模型

- **User**: 用户表（客户和管理员）
- **Company**: 企业/办公楼表
- **Product**: 产品表
- **Order**: 订单表
- **OrderItem**: 订单项表

## 安全特性

- 密码使用Werkzeug进行哈希加密
- Flask Session管理用户状态
- CSRF保护（Flask-WTF）
- 权限验证装饰器
- SQL注入防护（使用ORM）
- XSS防护（Jinja2自动转义）

## 开发说明

### 添加新功能

1. 在 `models.py` 中添加数据模型（如需要）
2. 在 `routes/` 中添加路由处理函数
3. 在 `templates/` 中添加HTML模板
4. 在 `static/css/style.css` 中添加样式（如需要）

### 数据库迁移

当前使用SQLite数据库，数据库文件为 `coffee_shop.db`。

如需重置数据库，删除 `coffee_shop.db` 文件后重新运行应用即可。

## 注意事项

1. **生产环境部署**
   - 修改 `SECRET_KEY` 为安全的随机字符串
   - 使用更强大的数据库（如PostgreSQL）
   - 配置HTTPS
   - 设置适当的文件上传限制

2. **文件上传**
   - 产品图片存储在 `static/images/` 目录
   - 最大文件大小限制为16MB

3. **Session安全**
   - 生产环境应设置 `SESSION_COOKIE_SECURE = True`
   - 设置 `SESSION_COOKIE_HTTPONLY = True`

## 许可证

MIT License

## 作者

办公楼咖啡点单系统开发团队

