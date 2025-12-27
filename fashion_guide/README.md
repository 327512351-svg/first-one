# 智能穿衣指南应用

一个基于Flask的Web应用，根据实时天气和用户性别提供个性化的穿衣建议，并生成动漫风格的虚拟形象展示推荐服装。

## 功能特点

- 🌤️ **实时天气获取**: 使用和风天气API获取用户当前位置的实时天气数据
- 👔 **智能推荐**: 根据温度、天气状况、性别生成个性化的服装推荐
- 🎨 **虚拟形象**: 动漫风格的2D虚拟形象，支持性别切换
- 🤖 **AI生成**: 使用Stable Diffusion AI生成美观的服装图片
- 📱 **响应式设计**: 完美适配桌面端和移动端

## 技术栈

- **后端**: Flask 3.0
- **数据库**: SQLite + SQLAlchemy
- **天气API**: 和风天气API (QWeather)
- **AI图片生成**: Replicate Stable Diffusion API
- **前端**: HTML5 + CSS3 + JavaScript (Canvas)

## 安装和运行

### 1. 安装依赖

```bash
cd fashion_guide
pip install -r requirements.txt
```

### 2. 配置API密钥

复制 `.env.example` 为 `.env` 并填入您的API密钥：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```
QWEATHER_API_KEY=your_qweather_api_key_here
REPLICATE_API_TOKEN=your_replicate_api_token_here
```

**获取API密钥**:
- 和风天气API: https://dev.qweather.com/
- Replicate API: https://replicate.com/

### 3. 运行应用

```bash
python app.py
```

应用将在 `http://localhost:5002` 启动

## 使用说明

1. **选择性别**: 点击"男性"或"女性"按钮
2. **获取推荐**: 点击"获取穿搭推荐"按钮
3. **授权定位**: 浏览器会请求位置权限，允许后自动获取天气
4. **查看推荐**: 系统会显示天气信息和推荐的服装搭配
5. **查看虚拟形象**: AI生成的服装图片会显示在虚拟形象上

## 项目结构

```
fashion_guide/
├── app.py                 # Flask主应用
├── config.py              # 配置文件
├── models.py              # 数据库模型
├── requirements.txt       # Python依赖
├── routes/                # 路由模块
│   ├── main.py           # 主页面路由
│   └── api.py             # API路由
├── services/              # 服务模块
│   ├── weather_service.py    # 天气服务
│   ├── clothing_service.py   # 服装推荐服务
│   └── ai_service.py         # AI图片生成服务
├── static/                # 静态文件
│   ├── css/
│   ├── js/
│   └── images/
├── templates/             # HTML模板
└── utils/                 # 工具函数
```

## 注意事项

1. **API密钥**: 必须配置和风天气API密钥才能获取真实天气数据
2. **AI生成**: Replicate API需要网络连接，首次生成可能需要较长时间
3. **位置权限**: 应用需要浏览器位置权限才能获取天气
4. **成本控制**: AI API调用有成本，建议实现缓存机制

## 开发说明

### 添加新的服装推荐规则

编辑 `services/clothing_service.py` 中的 `_get_male_outfit()` 或 `_get_female_outfit()` 方法。

### 自定义虚拟形象

编辑 `static/js/avatar.js` 中的绘制方法来自定义虚拟形象的外观。

### 更换AI服务

编辑 `services/ai_service.py` 中的 `generate_clothing_image()` 方法来使用其他AI服务。

## 许可证

MIT License

