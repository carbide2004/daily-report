import json
import os
from datetime import datetime
from typing import Dict, List
from .news_collector import NewsCollector
from .ollama_client import OllamaClient

class NewsAnalyzer:
    """新闻分析器，负责分析新闻并生成报告"""
    
    def __init__(self, ollama_client: OllamaClient):
        self.ollama_client = ollama_client
        self.news_collector = NewsCollector()
        self.reports_dir = os.getenv('REPORTS_DIR', 'reports')
        
        # 确保报告目录存在
        os.makedirs(self.reports_dir, exist_ok=True)
        
        # 支持的行业列表
        self.industries = [
            'technology', 'finance', 'healthcare', 
            'automotive', 'energy', 'general'
        ]
    
    def analyze_daily_news(self) -> Dict:
        """
        分析当日新闻并生成报告
        
        Returns:
            分析结果字典
        """
        print("开始每日新闻分析...")
        
        # 检查Ollama连接
        if not self.ollama_client.check_connection():
            raise Exception("无法连接到Ollama服务，请确保Ollama正在运行")
        
        all_reports = {}
        industry_news = {}
        
        # 收集各行业新闻
        for industry in self.industries:
            try:
                news_items = self.news_collector.collect_industry_news(industry)
                industry_news[industry] = news_items
                
                if news_items:
                    # 分析该行业新闻
                    report = self.analyze_industry_news(industry, news_items)
                    all_reports[industry] = report
                else:
                    print(f"未找到 {industry} 行业新闻")
                
            except Exception as e:
                print(f"分析 {industry} 行业新闻时出错: {e}")
                continue
        
        # 生成综合报告
        if all_reports:
            summary_report = self.generate_summary_report(all_reports)
            all_reports['summary'] = summary_report
        
        # 保存报告
        self.save_reports(all_reports)
        
        # 保存原始新闻数据
        self.news_collector.save_news_data(industry_news)
        
        print(f"新闻分析完成，生成了 {len(all_reports)} 个报告")
        return all_reports
    
    def analyze_industry_news(self, industry: str, news_items: List[Dict]) -> Dict:
        """
        分析特定行业的新闻
        
        Args:
            industry: 行业名称
            news_items: 新闻项目列表
        
        Returns:
            行业分析报告
        """
        print(f"正在分析 {industry} 行业新闻...")
        
        # 准备新闻内容
        news_content = self.prepare_news_content(news_items)
        
        if not news_content.strip():
            return {
                'industry': industry,
                'analysis': f"今日暂无 {industry} 行业相关新闻",
                'news_count': 0,
                'timestamp': datetime.now().isoformat()
            }
        
        # 使用Ollama分析
        analysis = self.ollama_client.analyze_news(news_content, industry)
        
        # 添加元数据
        analysis.update({
            'industry': industry,
            'news_count': len(news_items),
            'timestamp': datetime.now().isoformat()
        })
        
        return analysis
    
    def prepare_news_content(self, news_items: List[Dict]) -> str:
        """
        准备用于分析的新闻内容
        
        Args:
            news_items: 新闻项目列表
        
        Returns:
            格式化的新闻内容
        """
        content_parts = []
        
        for i, news in enumerate(news_items[:10], 1):  # 限制最多10条新闻
            title = news.get('title', '')
            summary = news.get('summary', '')
            content = news.get('content', '')
            
            # 优先使用完整内容，否则使用摘要
            text = content if content else summary
            
            if title and text:
                news_text = f"新闻 {i}:\n标题: {title}\n内容: {text}\n"
                content_parts.append(news_text)
        
        return "\n---\n".join(content_parts)
    
    def generate_summary_report(self, industry_reports: Dict) -> Dict:
        """
        生成综合报告
        
        Args:
            industry_reports: 各行业报告字典
        
        Returns:
            综合报告
        """
        print("正在生成综合市场报告...")
        
        # 过滤掉无效报告
        valid_reports = [
            report for report in industry_reports.values()
            if report.get('news_count', 0) > 0
        ]
        
        if not valid_reports:
            return {
                'type': 'summary',
                'analysis': '今日暂无足够的新闻数据生成综合报告',
                'timestamp': datetime.now().isoformat()
            }
        
        # 生成综合分析
        summary_analysis = self.ollama_client.summarize_daily_reports(valid_reports)
        
        return {
            'type': 'summary',
            'analysis': summary_analysis,
            'industries_covered': list(industry_reports.keys()),
            'total_news': sum(r.get('news_count', 0) for r in valid_reports),
            'timestamp': datetime.now().isoformat()
        }
    
    def save_reports(self, reports: Dict):
        """
        保存报告到文件
        
        Args:
            reports: 报告字典
        """
        today = datetime.now().strftime('%Y-%m-%d')
        filename = os.path.join(self.reports_dir, f"reports_{today}.json")
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(reports, f, ensure_ascii=False, indent=2)
        
        print(f"报告已保存到: {filename}")
    
    def get_latest_reports(self) -> Dict:
        """
        获取最新的报告
        
        Returns:
            最新报告字典
        """
        today = datetime.now().strftime('%Y-%m-%d')
        filename = os.path.join(self.reports_dir, f"reports_{today}.json")
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            # 如果今天没有报告，尝试触发分析
            print("未找到今日报告，正在生成...")
            return self.analyze_daily_news()
    
    def get_industry_report(self, industry: str) -> Dict:
        """
        获取特定行业的报告
        
        Args:
            industry: 行业名称
        
        Returns:
            行业报告
        """
        reports = self.get_latest_reports()
        return reports.get(industry, {
            'industry': industry,
            'analysis': f'未找到 {industry} 行业报告',
            'timestamp': datetime.now().isoformat()
        })
    
    def get_available_industries(self) -> List[str]:
        """
        获取可用的行业列表
        
        Returns:
            行业列表
        """
        return self.industries