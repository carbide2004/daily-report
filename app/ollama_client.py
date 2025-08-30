import requests
import json
import os
from typing import Dict, List, Optional

class OllamaClient:
    """Ollama客户端，用于与本地Ollama服务通信"""
    
    def __init__(self):
        self.base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        self.model = os.getenv('OLLAMA_MODEL', 'llama3.1')
    
    def generate(self, prompt: str, system_prompt: str = None) -> str:
        """
        生成文本响应
        
        Args:
            prompt: 用户提示
            system_prompt: 系统提示
        
        Returns:
            生成的文本
        """
        url = f"{self.base_url}/api/generate"
        
        data = {
            "model": self.model,
            "prompt": prompt + "/no_think",
            "stream": False
        }
        
        if system_prompt:
            data["system"] = system_prompt
        
        try:
            response = requests.post(url, json=data, timeout=300)
            response.raise_for_status()
            
            result = response.json()
            return result.get('response', '')
        
        except requests.RequestException as e:
            print(f"Ollama请求错误: {e}")
            return ""
    
    def analyze_news(self, news_content: str, industry: str) -> Dict:
        """
        分析新闻内容
        
        Args:
            news_content: 新闻内容
            industry: 行业类别
        
        Returns:
            分析结果字典
        """
        system_prompt = f"""你是一个专业的{industry}行业分析师。请分析以下新闻内容，并提供：

1. 核心要点总结（3-5个要点）
2. 对{industry}行业的影响分析
3. 趋势预测
4. 投资建议或关注点

请用中文回答，格式要清晰易读。"""

        prompt = f"请分析以下{industry}相关新闻：\n\n{news_content}"
        
        response = self.generate(prompt, system_prompt)
        
        # 尝试解析结构化响应
        try:
            # 这里可以根据实际Ollama响应格式调整解析逻辑
            return {
                'analysis': response,
                'industry': industry,
                'timestamp': None
            }
        except Exception as e:
            print(f"解析分析结果错误: {e}")
            return {
                'analysis': response,
                'industry': industry,
                'timestamp': None
            }
    
    def summarize_daily_reports(self, industry_reports: List[Dict]) -> str:
        """
        汇总当日各行业报告
        
        Args:
            industry_reports: 各行业报告列表
        
        Returns:
            汇总报告
        """
        system_prompt = """你是一个资深的市场分析师。请根据提供的各行业分析报告，生成一份综合性的每日市场概览报告。

报告应包括：
1. 市场整体概况
2. 各行业要点总结
3. 跨行业趋势分析
4. 重点关注事项

请用专业但易懂的中文撰写。"""

        reports_text = "\n\n".join([
            f"## {report.get('industry', '未知行业')}\n{report.get('analysis', '')}"
            for report in industry_reports
        ])
        
        prompt = f"请基于以下各行业分析报告生成综合市场概览：\n\n{reports_text}"
        
        return self.generate(prompt, system_prompt)
    
    def check_connection(self) -> bool:
        """
        检查Ollama连接状态
        
        Returns:
            连接是否正常
        """
        try:
            url = f"{self.base_url}/api/tags"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return True
        except requests.RequestException:
            return False