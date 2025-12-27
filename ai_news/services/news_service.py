"""
新闻服务层
"""
from models import News, db
from datetime import datetime, timedelta
from config import Config
from sqlalchemy import desc, or_

class NewsService:
    """新闻服务类"""
    
    @staticmethod
    def get_news_list(page=1, per_page=None, category=None, source=None, is_hot=None, keyword=None):
        """获取新闻列表"""
        per_page = per_page or Config.NEWS_PER_PAGE
        
        query = News.query
        
        # 筛选条件
        if category:
            query = query.filter(News.category == category)
        if source:
            query = query.filter(News.source == source)
        if is_hot is not None:
            query = query.filter(News.is_hot == is_hot)
        if keyword:
            query = query.filter(
                or_(
                    News.title.contains(keyword),
                    News.summary.contains(keyword),
                    News.content.contains(keyword)
                )
            )
        
        # 排序：优先显示热门和最新
        query = query.order_by(desc(News.is_hot), desc(News.publish_time), desc(News.crawl_time))
        
        # 分页
        pagination = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return {
            'items': [news.to_dict() for news in pagination.items],
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }
    
    @staticmethod
    def get_news_by_id(news_id):
        """根据ID获取新闻"""
        news = News.query.get_or_404(news_id)
        news.increment_views()
        return news.to_dict()
    
    @staticmethod
    def get_hot_news(limit=10):
        """获取爆款新闻"""
        # 更新爆款标记
        NewsService.update_hot_news()
        
        hot_news = News.query.filter(News.is_hot == True)\
            .order_by(desc(News.views), desc(News.publish_time))\
            .limit(limit)\
            .all()
        
        return [news.to_dict() for news in hot_news]
    
    @staticmethod
    def update_hot_news():
        """更新爆款新闻标记"""
        threshold = Config.HOT_NEWS_THRESHOLD
        days = Config.HOT_NEWS_DAYS
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # 标记符合条件的新闻为爆款
        News.query.filter(
            News.views >= threshold,
            News.publish_time >= cutoff_date
        ).update({News.is_hot: True}, synchronize_session=False)
        
        # 取消不符合条件的爆款标记
        News.query.filter(
            or_(
                News.views < threshold,
                News.publish_time < cutoff_date
            ),
            News.is_hot == True
        ).update({News.is_hot: False}, synchronize_session=False)
        
        db.session.commit()
    
    @staticmethod
    def like_news(news_id):
        """点赞新闻"""
        news = News.query.get_or_404(news_id)
        news.likes += 1
        db.session.commit()
        return news.likes
    
    @staticmethod
    def get_categories():
        """获取所有分类"""
        categories = db.session.query(News.category).distinct().all()
        return [cat[0] for cat in categories if cat[0]]
    
    @staticmethod
    def get_sources():
        """获取所有新闻源"""
        sources = db.session.query(News.source).distinct().all()
        return [src[0] for src in sources if src[0]]
    
    @staticmethod
    def get_statistics():
        """获取统计信息"""
        total_news = News.query.count()
        hot_news_count = News.query.filter(News.is_hot == True).count()
        total_views = db.session.query(db.func.sum(News.views)).scalar() or 0
        total_likes = db.session.query(db.func.sum(News.likes)).scalar() or 0
        
        return {
            'total_news': total_news,
            'hot_news_count': hot_news_count,
            'total_views': total_views,
            'total_likes': total_likes
        }

