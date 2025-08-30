import requests
import feedparser
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict
from bs4 import BeautifulSoup
import time

class NewsCollector:
    """新闻收集器，从各种来源获取新闻"""
    
    def __init__(self):
        self.config_path = os.getenv('RSS_FEEDS_CONFIG', 'config/rss_feeds.json')
        self.news_api_key = os.getenv('NEWS_API_KEY')
        self.data_dir = os.getenv('DATA_DIR', 'data')
        
        # 确保数据目录存在
        os.makedirs(self.data_dir, exist_ok=True)
    
    def load_rss_config(self) -> Dict:
        """加载RSS源配置"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            # 返回默认配置
            return self.get_default_rss_config()
    
    def get_default_rss_config(self) -> Dict:
        """获取默认RSS配置"""
        return {
            "technology": [
                "https://techcrunch.com/feed/",
                "https://www.theverge.com/rss/index.xml"
            ],
            "finance": [
                "https://feeds.bloomberg.com/markets/news.rss",
                "https://www.reuters.com/business/finance"
            ],
            "healthcare": [
                "https://www.pharmaceutical-technology.com/feed/"
            ],
            "automotive": [
                "https://www.autoblog.com/rss.xml"
            ],
            "energy": [
                "https://www.energy-storage.news/feed/"
            ]
        }
    
    def fetch_rss_news(self, industry: str) -> List[Dict]:
        """
        从RSS源获取新闻
        
        Args:
            industry: 行业类别
        
        Returns:
            新闻列表
        """
        config = self.load_rss_config()
        feeds = config.get(industry, [])
        news_items = []
        
        for feed_url in feeds:
            try:
                print(f"正在获取 {industry} 新闻从: {feed_url}")
                feed = feedparser.parse(feed_url)
                
                for entry in feed.entries[:10]:  # 限制每个源最多10条新闻
                    # 只获取最近24小时的新闻
                    if hasattr(entry, 'published_parsed'):
                        pub_time = datetime(*entry.published_parsed[:6])
                        if datetime.now() - pub_time > timedelta(days=1):
                            continue
                    
                    news_item = {
                        'title': entry.get('title', ''),
                        'link': entry.get('link', ''),
                        'summary': entry.get('summary', ''),
                        'published': entry.get('published', ''),
                        'source': feed_url,
                        'industry': industry
                    }
                    
                    # 尝试获取完整内容
                    full_content = self.extract_full_content(entry.get('link', ''))
                    if full_content:
                        news_item['content'] = full_content
                    
                    news_items.append(news_item)
                
                # 避免请求过于频繁
                time.sleep(1)
                
            except Exception as e:
                print(f"获取RSS源 {feed_url} 时出错: {e}")
                continue
        
        return news_items
    
    def extract_full_content(self, url: str) -> str:
        """
        提取新闻完整内容
        
        Args:
            url: 新闻链接
        
        Returns:
            新闻内容
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 移除脚本和样式元素
            for script in soup(["script", "style"]):
                script.decompose()
            
            # 尝试找到主要内容区域
            content_selectors = [
                'article', '.article-content', '.post-content', 
                '.entry-content', '.content', 'main'
            ]
            
            content = ""
            for selector in content_selectors:
                elements = soup.select(selector)
                if elements:
                    content = elements[0].get_text(strip=True)
                    break
            
            if not content:
                # 如果没找到特定选择器，获取body内容
                body = soup.find('body')
                if body:
                    content = body.get_text(strip=True)
            
            # 清理内容
            lines = [line.strip() for line in content.split('\n') if line.strip()]
            return '\n'.join(lines)[:5000]  # 限制长度
            
        except Exception as e:
            print(f"提取内容失败 {url}: {e}")
            return ""
    
    def fetch_news_api(self, industry: str) -> List[Dict]:
        """
        从News API获取新闻（如果配置了API密钥）
        
        Args:
            industry: 行业类别
        
        Returns:
            新闻列表
        """
        if not self.news_api_key:
            return []
        
        # 行业关键词映射
        keywords_map = {
            'technology': 'technology OR AI OR software OR tech',
            'finance': 'finance OR banking OR stock OR investment',
            'healthcare': 'healthcare OR medical OR pharmaceutical',
            'automotive': 'automotive OR car OR vehicle OR Tesla',
            'energy': 'energy OR renewable OR oil OR solar'
        }
        
        keywords = keywords_map.get(industry, industry)
        
        try:
            url = "https://newsapi.org/v2/everything"
            params = {
                'q': keywords,
                'apiKey': self.news_api_key,
                'language': 'en',
                'sortBy': 'publishedAt',
                'from': (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'),
                'pageSize': 20
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            news_items = []
            
            for article in data.get('articles', []):
                news_item = {
                    'title': article.get('title', ''),
                    'link': article.get('url', ''),
                    'summary': article.get('description', ''),
                    'content': article.get('content', ''),
                    'published': article.get('publishedAt', ''),
                    'source': article.get('source', {}).get('name', ''),
                    'industry': industry
                }
                news_items.append(news_item)
            
            return news_items
            
        except Exception as e:
            print(f"News API请求失败: {e}")
            return []
    
    def collect_industry_news(self, industry: str) -> List[Dict]:
        """
        收集特定行业的新闻
        
        Args:
            industry: 行业类别
        
        Returns:
            新闻列表
        """
        print(f"正在收集 {industry} 行业新闻...")
        
        # 从RSS源获取新闻
        rss_news = self.fetch_rss_news(industry)
        
        # 从News API获取新闻
        api_news = self.fetch_news_api(industry)
        
        # 合并并去重
        all_news = rss_news + api_news
        
        # 简单去重（基于标题）
        seen_titles = set()
        unique_news = []
        
        for news in all_news:
            title = news.get('title', '').lower()
            if title and title not in seen_titles:
                seen_titles.add(title)
                unique_news.append(news)
        
        print(f"收集到 {len(unique_news)} 条 {industry} 新闻")
        return unique_news
    
    def save_news_data(self, news_data: Dict):
        """
        保存新闻数据到文件
        
        Args:
            news_data: 新闻数据字典
        """
        today = datetime.now().strftime('%Y-%m-%d')
        filename = os.path.join(self.data_dir, f"news_{today}.json")
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(news_data, f, ensure_ascii=False, indent=2)
        
        print(f"新闻数据已保存到: {filename}")
    
    def load_news_data(self, date: str = None) -> Dict:
        """
        加载新闻数据
        
        Args:
            date: 日期字符串，默认为今天
        
        Returns:
            新闻数据字典
        """
        if not date:
            date = datetime.now().strftime('%Y-%m-%d')
        
        filename = os.path.join(self.data_dir, f"news_{date}.json")
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}