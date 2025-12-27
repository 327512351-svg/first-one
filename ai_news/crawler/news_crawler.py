"""
新闻爬虫模块
"""
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time
import re
from urllib.parse import urljoin, urlparse
from config import Config
from models import db, News
from crawler.sources import NEWS_SOURCES, SAMPLE_NEWS

class NewsCrawler:
    """新闻爬虫类"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': Config.CRAWLER_USER_AGENT
        })
        self.request_delay = Config.CRAWLER_REQUEST_DELAY
    
    def fetch_page(self, url, retries=3):
        """获取网页内容"""
        for attempt in range(retries):
            try:
                time.sleep(self.request_delay)
                response = self.session.get(url, timeout=10)
                response.raise_for_status()
                response.encoding = response.apparent_encoding or 'utf-8'
                return response.text
            except Exception as e:
                if attempt == retries - 1:
                    print(f"获取页面失败 {url}: {str(e)}")
                    return None
                time.sleep(2 ** attempt)  # 指数退避
        return None
    
    def extract_text(self, element):
        """提取文本内容"""
        if element is None:
            return ''
        return element.get_text(strip=True)
    
    def extract_image(self, soup, base_url):
        """提取图片URL"""
        # 尝试多种方式提取图片
        img_selectors = [
            'meta[property="og:image"]',
            'meta[name="twitter:image"]',
            'img.article-image',
            'img[src*="article"]',
            'img[src*="news"]',
            'article img',
            '.content img',
            'img'
        ]
        
        for selector in img_selectors:
            img = soup.select_one(selector)
            if img:
                img_url = img.get('content') or img.get('src')
                if img_url:
                    if img_url.startswith('//'):
                        img_url = 'https:' + img_url
                    elif img_url.startswith('/'):
                        img_url = urljoin(base_url, img_url)
                    elif not img_url.startswith('http'):
                        img_url = urljoin(base_url, img_url)
                    return img_url
        
        return None
    
    def parse_date(self, date_str):
        """解析日期字符串"""
        if not date_str:
            return None
        
        # 常见的日期格式
        date_formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%dT%H:%M:%SZ',
            '%Y-%m-%d',
            '%Y/%m/%d %H:%M:%S',
            '%Y/%m/%d',
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_str.strip(), fmt)
            except:
                continue
        
        return None
    
    def crawl_rss(self, rss_url, source_name):
        """爬取RSS源"""
        try:
            html = self.fetch_page(rss_url)
            if not html:
                return []
            
            soup = BeautifulSoup(html, 'xml')
            items = soup.find_all('item')
            news_list = []
            
            for item in items[:10]:  # 限制每次爬取数量
                try:
                    title = self.extract_text(item.find('title'))
                    link = item.find('link')
                    url = self.extract_text(link) if link else None
                    if not url and link:
                        url = link.get('href') or link.get_text()
                    
                    description = self.extract_text(item.find('description'))
                    pub_date = self.extract_text(item.find('pubDate'))
                    
                    if not title or not url:
                        continue
                    
                    # 检查是否已存在
                    existing = News.query.filter_by(url=url).first()
                    if existing:
                        continue
                    
                    # 解析发布时间
                    publish_time = self.parse_date(pub_date)
                    
                    news_data = {
                        'title': title[:500],
                        'summary': description[:1000] if description else None,
                        'source': source_name,
                        'url': url[:1000],
                        'category': 'AI',
                        'publish_time': publish_time
                    }
                    
                    news_list.append(news_data)
                except Exception as e:
                    print(f"解析RSS条目失败: {str(e)}")
                    continue
            
            return news_list
        except Exception as e:
            print(f"爬取RSS失败 {rss_url}: {str(e)}")
            return []
    
    def crawl_article(self, url, source_name):
        """爬取文章详情"""
        try:
            html = self.fetch_page(url)
            if not html:
                return None
            
            soup = BeautifulSoup(html, 'lxml')
            
            # 提取标题
            title_selectors = ['h1', '.title', '.article-title', 'title']
            title = None
            for selector in title_selectors:
                title_elem = soup.select_one(selector)
                if title_elem:
                    title = self.extract_text(title_elem)
                    break
            
            # 提取内容
            content_selectors = [
                '.article-content',
                '.content',
                'article',
                '.post-content',
                'main'
            ]
            content = None
            for selector in content_selectors:
                content_elem = soup.select_one(selector)
                if content_elem:
                    # 移除script和style标签
                    for script in content_elem(['script', 'style']):
                        script.decompose()
                    content = self.extract_text(content_elem)
                    if len(content) > 100:  # 确保内容足够长
                        break
            
            # 提取图片
            image_url = self.extract_image(soup, url)
            
            return {
                'title': title,
                'content': content,
                'image_url': image_url
            }
        except Exception as e:
            print(f"爬取文章失败 {url}: {str(e)}")
            return None
    
    def crawl_all_sources(self):
        """爬取所有新闻源"""
        all_news = []
        
        for source in NEWS_SOURCES:
            if not source.get('enabled', True):
                continue
            
            print(f"正在爬取: {source['name']}")
            
            # 优先使用RSS
            if source.get('rss_url'):
                news_list = self.crawl_rss(source['rss_url'], source['name'])
                all_news.extend(news_list)
            
            time.sleep(self.request_delay)
        
        return all_news
    
    def save_news(self, news_data_list):
        """保存新闻到数据库"""
        saved_count = 0
        for news_data in news_data_list:
            try:
                # 检查是否已存在
                existing = News.query.filter_by(url=news_data['url']).first()
                if existing:
                    continue
                
                # 如果没有图片，使用占位图
                if not news_data.get('image_url'):
                    news_data['image_url'] = f"https://via.placeholder.com/400x300?text={news_data['title'][:20]}"
                
                news = News(**news_data)
                db.session.add(news)
                saved_count += 1
            except Exception as e:
                print(f"保存新闻失败: {str(e)}")
                db.session.rollback()
                continue
        
        try:
            db.session.commit()
            print(f"成功保存 {saved_count} 条新闻")
        except Exception as e:
            print(f"提交失败: {str(e)}")
            db.session.rollback()
        
        return saved_count
    
    def load_sample_news(self):
        """加载示例新闻数据（已禁用，仅保留真实新闻）
        
        如需启用示例数据用于测试，可以手动调用此方法
        """
        # 此方法已禁用，不再加载示例新闻
        # 如需启用，取消下面的注释
        # news_list = []
        # for sample in SAMPLE_NEWS:
        #     existing = News.query.filter_by(url=sample['url']).first()
        #     if existing:
        #         continue
        #     publish_time = None
        #     if sample.get('publish_time'):
        #         publish_time = self.parse_date(sample['publish_time'])
        #     news_data = {
        #         'title': sample['title'],
        #         'summary': sample['summary'],
        #         'source': sample['source'],
        #         'url': sample['url'],
        #         'category': sample['category'],
        #         'image_url': sample['image_url'],
        #         'publish_time': publish_time
        #     }
        #     news_list.append(news_data)
        # return self.save_news(news_list)
        return 0

def crawl_news():
    """爬取新闻的主函数"""
    crawler = NewsCrawler()
    
    # 爬取真实新闻源
    try:
        news_list = crawler.crawl_all_sources()
        if news_list:
            saved_count = crawler.save_news(news_list)
            if saved_count > 0:
                print(f"成功爬取并保存 {saved_count} 条新闻")
            else:
                print("没有新新闻需要保存")
        else:
            print("未获取到新闻数据")
    except Exception as e:
        print(f"爬取新闻时出错: {str(e)}")
        print("请检查网络连接或新闻源配置")

