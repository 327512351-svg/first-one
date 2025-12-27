# AI 图片生成功能设置指南

## 概述

应用现在支持使用 Gemini 3 / Google Generative AI 来生成菜谱步骤的图片。这是一个可选功能，如果未配置 API key，应用会自动使用占位图片。

## 设置步骤

### 1. 获取 API Key

1. 访问 [Google AI Studio](https://makersuite.google.com/app/apikey)
2. 登录你的 Google 账号
3. 创建新的 API key
4. 复制 API key（格式类似：`AIza...`）

### 2. 安装依赖

```bash
pip install google-generativeai>=0.3.0 requests>=2.31.0
```

或者安装所有依赖：

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

#### 方法 1：使用环境变量（推荐）

```bash
export GEMINI_API_KEY="your-api-key-here"
export USE_AI_IMAGES="true"
```

#### 方法 2：在启动脚本中设置

编辑 `start_app.sh` 或创建新的启动脚本：

```bash
#!/bin/bash
export GEMINI_API_KEY="your-api-key-here"
export USE_AI_IMAGES="true"
cd /Users/rocky/cursor
PYTHONPATH=/Users/rocky/cursor python3 recipe_app/app.py
```

#### 方法 3：在代码中直接设置（不推荐，安全性较低）

修改 `app.py`：

```python
app.config['GEMINI_API_KEY'] = 'your-api-key-here'
app.config['USE_AI_IMAGES'] = True
```

### 4. 启动应用

```bash
cd /Users/rocky/cursor
PYTHONPATH=/Users/rocky/cursor python3 recipe_app/app.py
```

## 功能说明

### AI 图片生成

- **启用条件**：设置 `USE_AI_IMAGES=true` 并提供有效的 `GEMINI_API_KEY`
- **缓存机制**：生成的图片会缓存在 `static/images/actions/` 目录
- **降级处理**：如果 AI 生成失败，自动使用占位图片
- **离线模式**：如果未设置 API key，应用完全离线运行

### 图片生成流程

1. 应用启动时检查是否启用 AI 图片
2. 如果启用，尝试为每个烹饪动作生成 AI 图片
3. 生成的图片缓存到本地，避免重复生成
4. 如果生成失败或未启用，使用占位图片

## 注意事项

### API 限制

- Google Generative AI API 可能有使用限制和费用
- 请查看 [Google AI 定价页面](https://ai.google.dev/pricing) 了解详情
- 建议设置使用配额以避免意外费用

### 图片生成服务

当前实现使用 Google Generative AI SDK。如果需要使用 Imagen API（Vertex AI），需要：

1. 设置 Google Cloud 项目
2. 启用 Vertex AI API
3. 安装 `google-cloud-aiplatform`
4. 配置服务账号认证

### 替代方案

如果不想使用 Google 的服务，可以修改 `ai_image_generator.py` 使用其他服务：

- OpenAI DALL-E
- Stability AI
- Midjourney API
- 其他图片生成服务

## 故障排除

### 问题：图片没有生成

1. 检查 API key 是否正确设置
2. 检查环境变量 `USE_AI_IMAGES` 是否为 `true`
3. 查看终端输出是否有错误信息
4. 确认已安装 `google-generativeai` 库

### 问题：API 调用失败

1. 检查网络连接
2. 验证 API key 是否有效
3. 检查 API 配额是否用完
4. 查看错误日志了解具体原因

### 问题：图片质量不理想

可以修改 `ai_image_generator.py` 中的 prompt 来改善图片质量。

## 安全建议

- **不要**将 API key 提交到 Git 仓库
- 使用环境变量或配置文件（添加到 `.gitignore`）
- 定期轮换 API key
- 设置 API 使用配额限制

## 示例配置

创建 `.env` 文件（记得添加到 `.gitignore`）：

```bash
GEMINI_API_KEY=your-api-key-here
USE_AI_IMAGES=true
RECIPE_APP_PORT=5008
```

然后在启动脚本中加载：

```bash
#!/bin/bash
set -a
source .env
set +a
python3 recipe_app/app.py
```

