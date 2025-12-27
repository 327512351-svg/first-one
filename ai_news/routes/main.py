"""
主路由
"""
from flask import Blueprint, render_template, jsonify, request
from services.news_service import NewsService

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """首页"""
    return render_template('index.html')

@main_bp.route('/news/<int:news_id>')
def news_detail(news_id):
    """新闻详情页"""
    return render_template('news_detail.html', news_id=news_id)

@main_bp.route('/api/news')
def get_news():
    """获取新闻列表API"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', type=int)
    category = request.args.get('category', type=str)
    source = request.args.get('source', type=str)
    is_hot = request.args.get('is_hot', type=str)
    keyword = request.args.get('keyword', type=str)
    
    # 转换is_hot参数
    is_hot_bool = None
    if is_hot:
        is_hot_bool = is_hot.lower() == 'true'
    
    result = NewsService.get_news_list(
        page=page,
        per_page=per_page,
        category=category,
        source=source,
        is_hot=is_hot_bool,
        keyword=keyword
    )
    
    return jsonify(result)

@main_bp.route('/api/news/<int:news_id>')
def get_news_detail(news_id):
    """获取新闻详情API"""
    news = NewsService.get_news_by_id(news_id)
    return jsonify(news)

@main_bp.route('/api/hot')
def get_hot_news():
    """获取爆款新闻API"""
    limit = request.args.get('limit', 10, type=int)
    hot_news = NewsService.get_hot_news(limit=limit)
    return jsonify({'items': hot_news})

@main_bp.route('/api/news/<int:news_id>/like', methods=['POST'])
def like_news(news_id):
    """点赞新闻API"""
    likes = NewsService.like_news(news_id)
    return jsonify({'likes': likes})

@main_bp.route('/api/categories')
def get_categories():
    """获取分类列表API"""
    categories = NewsService.get_categories()
    return jsonify({'categories': categories})

@main_bp.route('/api/sources')
def get_sources():
    """获取新闻源列表API"""
    sources = NewsService.get_sources()
    return jsonify({'sources': sources})

@main_bp.route('/api/statistics')
def get_statistics():
    """获取统计信息API"""
    stats = NewsService.get_statistics()
    return jsonify(stats)

