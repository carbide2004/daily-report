from flask import Flask, render_template, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
import schedule
import time
from threading import Thread

from app.news_analyzer import NewsAnalyzer
from app.ollama_client import OllamaClient

load_dotenv()

app = Flask(__name__)
CORS(app)

# 初始化组件
ollama_client = OllamaClient()
news_analyzer = NewsAnalyzer(ollama_client)

@app.route('/')
def index():
    """主页面"""
    return render_template('index.html')

@app.route('/api/reports')
def get_reports():
    """获取所有行业报告"""
    try:
        reports = news_analyzer.get_latest_reports()
        return jsonify({
            'success': True,
            'data': reports
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/reports/<industry>')
def get_industry_report(industry):
    """获取特定行业报告"""
    try:
        report = news_analyzer.get_industry_report(industry)
        return jsonify({
            'success': True,
            'data': report
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/analyze')
def trigger_analysis():
    """手动触发新闻分析"""
    try:
        news_analyzer.analyze_daily_news()
        return jsonify({
            'success': True,
            'message': '分析完成'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def run_scheduled_analysis():
    """运行定时任务"""
    schedule.every().day.at("08:00").do(news_analyzer.analyze_daily_news)
    
    while True:
        schedule.run_pending()
        time.sleep(60)

if __name__ == '__main__':
    # 启动定时任务线程
    scheduler_thread = Thread(target=run_scheduled_analysis, daemon=True)
    scheduler_thread.start()
    
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    app.run(host='0.0.0.0', port=port, debug=debug)