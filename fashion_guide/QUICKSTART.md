# 快速开始指南

## 1. 安装依赖

```bash
cd fashion_guide
pip install -r requirements.txt
```

或者使用虚拟环境：

```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2. 配置API密钥（可选）

创建 `.env` 文件并添加您的API密钥：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```
QWEATHER_API_KEY=your_key_here
REPLICATE_API_TOKEN=your_token_here
```

**注意**: 
- 如果没有配置和风天气API密钥，应用会使用模拟天气数据
- 如果没有配置Replicate API token，应用会跳过AI图片生成，但仍会显示推荐信息

## 3. 创建占位图片（可选）

```bash
python utils/create_placeholder.py
```

## 4. 启动应用

**方法一：直接运行**
```bash
python app.py
```

**方法二：使用启动脚本**
```bash
chmod +x start.sh
./start.sh
```

应用将在 `http://localhost:5002` 启动

## 5. 使用应用

1. 打开浏览器访问 `http://localhost:5002`
2. 选择您的性别（男性/女性）
3. 点击"获取穿搭推荐"按钮
4. 允许浏览器获取您的位置（用于获取天气）
5. 查看推荐的服装搭配和虚拟形象

## 功能说明

### 已实现的功能

✅ 实时天气获取（和风天气API或模拟数据）
✅ 根据天气和性别生成服装推荐
✅ 动漫风格2D虚拟形象（Canvas绘制）
✅ 性别切换功能
✅ AI图片生成（需要Replicate API）
✅ 响应式UI设计
✅ 移动端适配
✅ 加载状态和错误处理

### 技术特点

- 使用Canvas绘制虚拟形象，支持实时更新
- 智能推荐算法，根据温度、天气状况、性别生成个性化推荐
- 模块化设计，易于扩展和维护
- 优雅的错误处理和用户提示

## 故障排除

### 问题：无法获取位置

**解决方案**: 
- 确保浏览器允许位置权限
- 检查HTTPS设置（某些浏览器要求HTTPS才能使用定位）

### 问题：AI图片生成失败

**解决方案**:
- 检查Replicate API token是否正确配置
- 检查网络连接
- 即使生成失败，推荐信息仍会正常显示

### 问题：天气数据不准确

**解决方案**:
- 配置和风天气API密钥以获取真实天气数据
- 确保位置权限已授予

## 下一步

- 添加更多服装推荐规则
- 优化虚拟形象外观
- 添加历史记录功能
- 实现图片缓存机制
- 添加更多AI模型选项

