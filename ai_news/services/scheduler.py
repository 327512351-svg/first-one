"""
定时任务模块
"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from config import Config
from crawler.news_crawler import crawl_news
from services.news_service import NewsService
import atexit

scheduler = None

def scheduled_crawl(app):
    """定时爬取任务"""
    print("开始定时爬取新闻...")
    try:
        with app.app_context():
            crawl_news()
            # 更新爆款新闻标记
            NewsService.update_hot_news()
        print("定时爬取完成")
    except Exception as e:
        print(f"定时爬取出错: {str(e)}")

def start_scheduler(app):
    """启动定时任务"""
    global scheduler
    
    if scheduler is not None:
        return
    
    scheduler = BackgroundScheduler()
    scheduler.start()
    
    # 添加定时任务
    interval = Config.CRAWLER_INTERVAL
    scheduler.add_job(
        func=lambda: scheduled_crawl(app),
        trigger=IntervalTrigger(seconds=interval),
        id='crawl_news_job',
        name='爬取新闻任务',
        replace_existing=True
    )
    
    # 立即执行一次
    scheduled_crawl(app)
    
    # 注册退出时的清理函数
    atexit.register(lambda: scheduler.shutdown())
    
    print(f"定时任务已启动，更新间隔: {interval}秒")

def stop_scheduler():
    """停止定时任务"""
    global scheduler
    if scheduler:
        scheduler.shutdown()
        scheduler = None

