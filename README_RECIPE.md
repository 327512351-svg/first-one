# 离线菜谱生成器（无需 API Key）

这是一个**完全离线**的菜谱小程序：在网页里选择菜品与份数，生成**图文步骤**，并计算**卡路里/宏量营养（估算）**。

> 图片为**内置步骤示意图**（按步骤 action 映射），不会联网生成。

## 运行方式

### 1) 安装依赖

```bash
cd /Users/rocky/cursor
pip3 install -r requirements.txt
```

### 2) 启动服务

推荐用模块方式启动（避免 import 路径问题）：

```bash
cd /Users/rocky/cursor
RECIPE_APP_PORT=5001 RECIPE_APP_DEBUG=0 python3 -m recipe_app.app
```

然后浏览器打开：
- `http://127.0.0.1:5001/`

端口被占用时可换端口，例如：

```bash
RECIPE_APP_PORT=5002 python3 -m recipe_app.app
```

## 菜谱模板：如何新增/修改菜

目录：`recipe_app/data/recipes/`

规则：
- **一个菜一个 JSON 文件**
- 文件名建议与 `id` 一致：`{id}.json`

最小字段示例：

```json
{
  "id": "example_dish",
  "name": "示例菜",
  "default_servings": 2,
  "ingredients": [
    { "name": "鸡蛋", "amount_g": 100, "optional": false, "note": "约2个" }
  ],
  "steps": [
    { "title": "准备", "text": "打蛋。", "action": "mix", "time_min": 2, "heat_level": "none" }
  ],
  "tags": { "cuisine": "家常", "difficulty": "easy", "spicy_level": "none", "total_time_min": 10 }
}
```

### action 可用值

动作图标映射在 `recipe_app/services/images.py`（`ACTION_SPECS`）中，常用：
- `prep` `wash` `cut` `mix` `marinate`
- `stir_fry` `fry` `boil` `steam`
- `simmer` `braise` `thicken`
- `caramelize` `pour` `finish` `plate`

如果 action 不在映射表里，会回退到 `prep` 的示意图。

## 营养表：如何补充食材数据

文件：`recipe_app/data/nutrition.csv`

格式：每 100g 的营养数据
- `name`：食材名（需与菜谱里的 `ingredients[].name` **一致**，否则会被认为缺失）
- `kcal_per_100g`
- `protein_g_per_100g`
- `fat_g_per_100g`
- `carbs_g_per_100g`

示例：

```csv
name,kcal_per_100g,protein_g_per_100g,fat_g_per_100g,carbs_g_per_100g
鸡蛋,143,12.6,9.5,0.7
```

> 页面会提示“未收录营养数据”的食材名，你按这个名字补进 CSV 即可。

## 说明与免责声明

- 营养/卡路里为**估算值**，不同品牌、切配误差、用油量与烹饪方式会导致明显差异，仅供参考。

# 离线菜谱应用

完全离线的菜谱应用程序，无需联网，无需API密钥，所有数据本地存储。

## 功能特点

- ✅ **完全离线**：不联网、无外部API、无需任何key
- ✅ **预置菜谱库**：10道家常菜，每道菜包含详细步骤
- ✅ **智能缩放**：根据份量自动调整食材用量
- ✅ **口味偏好**：支持设置咸淡、辣度偏好
- ✅ **营养计算**：基于内置营养表计算卡路里、蛋白质、脂肪、碳水
- ✅ **图文步骤**：每个步骤配有对应的动作示意图
- ✅ **打印友好**：支持打印和导出

## 项目结构

```
recipe_app/
├── app.py                 # Flask应用入口
├── routes/
│   └── main.py           # 路由处理
├── services/
│   ├── recipe_store.py   # 菜谱存储和检索
│   ├── recipe_renderer.py # 菜谱渲染（缩放、偏好调整）
│   ├── nutrition.py      # 营养计算
│   └── images.py         # 图片映射服务
├── data/
│   ├── recipes/          # 菜谱JSON文件
│   └── nutrition.csv     # 食材营养表
├── templates/            # HTML模板
├── static/
│   ├── css/             # 样式文件
│   ├── js/              # JavaScript文件
│   └── images/
│       └── actions/     # 动作示意图
└── generate_placeholders.py  # 生成占位图片脚本
```

## 快速开始

### 1. 安装依赖

```bash
pip install Flask==3.0.0
```

### 2. 生成占位图片（可选）

如果占位图片不存在，运行：

```bash
cd recipe_app
python3 generate_placeholders.py
```

### 3. 启动应用

```bash
cd recipe_app
python3 app.py
```

应用将在 `http://localhost:5008` 启动。

## 使用方法

1. **选择菜品**：在首页勾选想要制作的菜品
2. **设置偏好**：
   - 选择份量（人数）
   - 设置咸淡偏好（偏淡/正常/偏咸）
   - 设置辣度（微辣/正常/重辣）
   - 可选：输入已有食材（用逗号分隔）
3. **查看菜谱**：点击"生成菜谱"查看详细的制作步骤
4. **打印**：点击打印按钮可以打印菜谱

## 菜谱模板格式

每个菜谱是一个JSON文件，位于 `data/recipes/` 目录：

```json
{
  "name": "菜名",
  "default_servings": 2,
  "ingredients": [
    {
      "name": "食材名",
      "amount_g": 100,
      "optional": false,
      "substitutes": ["替代食材"]
    }
  ],
  "steps": [
    {
      "title": "步骤标题",
      "text": "步骤说明",
      "action": "cut|mix|fry|stir_fry|boil|braise|steam",
      "time_min": 10,
      "heat_level": "none|low|medium|high"
    }
  ],
  "tags": {
    "cuisine": "菜系",
    "spicy_level": "辣度",
    "difficulty": "难度"
  }
}
```

## 营养数据

营养数据存储在 `data/nutrition.csv` 中，格式：

```
食材名,每100g热量(kcal),每100g蛋白质(g),每100g脂肪(g),每100g碳水(g)
```

## 添加新菜谱

1. 在 `data/recipes/` 目录创建新的JSON文件
2. 按照上述模板格式编写菜谱
3. 确保食材名称与 `nutrition.csv` 中的名称匹配
4. 重启应用即可看到新菜谱

## 动作图片

每个步骤的 `action` 字段对应一个动作类型，系统会在 `static/images/actions/` 目录查找对应的图片：

- `cut.png` - 切配
- `mix.png` - 混合
- `fry.png` - 油炸
- `stir_fry.png` - 翻炒
- `boil.png` - 焯水
- `braise.png` - 炖煮
- `steam.png` - 蒸制
- `default.png` - 默认图片

你可以用实际的烹饪动作图片替换这些占位图片。

## 技术栈

- **后端**：Flask
- **前端**：HTML + CSS + JavaScript
- **数据存储**：JSON文件 + CSV文件
- **图片处理**：Pillow (用于生成占位图片)

## 注意事项

- 营养信息基于内置食材营养表计算，不同品牌和做法会有偏差，仅供参考
- 份量缩放基于重量比例，实际烹饪时可能需要根据经验微调
- 动作图片为占位图片，建议替换为实际的烹饪示意图

## 后续增强（可选）

- 导出PDF功能
- 购物清单合并
- 用户上传真实图片替换示意图
- 更多菜谱模板
- 菜谱管理界面（添加/编辑自定义菜谱）

## 许可证

MIT License

