# AI新闻浏览网页

一个类似小红书风格的AI新闻聚合网站，展示全球AI相关新闻。

## 功能特性

- 📰 瀑布流卡片式布局，参考小红书设计风格
- 🔥 爆款新闻自动标记和筛选
- 🔍 多维度筛选（分类、来源、关键词搜索）
- ⏰ 定时自动更新新闻（默认每小时）
- 📱 响应式设计，支持移动端
- ❤️ 点赞和浏览量统计
- 🎨 现代化UI设计

## 技术栈

- **后端**: Flask 3.0
- **数据库**: SQLite
- **爬虫**: BeautifulSoup4 + requests
- **定时任务**: APScheduler
- **前端**: HTML/CSS/JavaScript (原生)

## 安装步骤

1. **安装依赖**
```bash
cd ai_news
pip install -r requirements.txt
```

2. **初始化数据库**
```bash
python app.py
```
首次运行会自动创建数据库并加载示例数据。

3. **启动应用**
```bash
python app.py
```

应用将在 `http://localhost:5003` 启动。

## 项目结构

```
ai_news/
├── app.py                 # Flask应用入口
├── config.py              # 配置文件
├── models.py              # 数据库模型
├── requirements.txt       # 依赖包
├── crawler/               # 爬虫模块
│   ├── news_crawler.py    # 新闻爬取逻辑
│   └── sources.py         # 新闻源配置
├── services/              # 业务逻辑
│   ├── news_service.py    # 新闻服务
│   └── scheduler.py       # 定时任务
├── routes/                # 路由
│   └── main.py            # 主路由
├── static/                # 静态资源
│   ├── css/
│   │   └── style.css      # 样式文件
│   └── js/
│       └── main.js        # 前端逻辑
└── templates/             # 模板
    ├── base.html          # 基础模板
    └── index.html         # 首页
```

## 配置说明

在 `config.py` 中可以配置：

- `CRAWLER_INTERVAL`: 爬虫更新间隔（秒），默认3600（1小时）
- `CRAWLER_REQUEST_DELAY`: 请求间隔（秒），默认2秒
- `NEWS_PER_PAGE`: 每页新闻数量，默认20
- `HOT_NEWS_THRESHOLD`: 爆款新闻浏览量阈值，默认100
- `HOT_NEWS_DAYS`: 爆款新闻时间范围（天），默认7天

## API接口

- `GET /` - 首页
- `GET /api/news` - 获取新闻列表（支持分页和筛选）
- `GET /api/news/<id>` - 获取新闻详情
- `GET /api/hot` - 获取爆款新闻
- `POST /api/news/<id>/like` - 点赞新闻
- `GET /api/categories` - 获取分类列表
- `GET /api/sources` - 获取新闻源列表
- `GET /api/statistics` - 获取统计信息

## 使用说明

1. **浏览新闻**: 打开首页即可浏览所有新闻
2. **筛选新闻**: 点击右上角"筛选"按钮，可以按分类、来源、类型筛选
3. **搜索新闻**: 在筛选面板中输入关键词搜索
4. **查看详情**: 点击新闻卡片可以跳转到原文链接
5. **点赞**: 点击新闻卡片上的❤️图标可以点赞

## 注意事项

- 首次运行会加载示例数据用于演示
- 真实新闻爬取需要网络连接
- 遵守各网站的robots.txt和使用条款
- 建议在生产环境中使用更强大的数据库（如PostgreSQL）

## 开发计划

- [ ] 添加更多新闻源
- [ ] 实现新闻详情页
- [ ] 添加用户收藏功能
- [ ] 优化爬虫性能
- [ ] 添加缓存机制

## 许可证

MIT License

