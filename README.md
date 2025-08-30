# Daily Report - 每日新闻分析系统

基于本地Ollama大模型的每日新闻分析和报告生成系统。

## 功能特性

- 🔍 自动收集多个行业的新闻（科技、金融、医疗、汽车、能源等）
- 🤖 使用本地Ollama模型进行新闻分析
- 📊 生成分行业和综合分析报告
- 🌐 简洁的Web界面展示报告
- ⏰ 支持定时自动分析
- 🔧 可配置的新闻源

## 系统要求

- Python 3.8+
- Ollama（本地运行）
- 推荐模型：llama3.1 或其他支持的模型

## 安装步骤

### 1. 克隆项目
```bash
git clone <repository-url>
cd daily_report
```

### 2. 安装Python依赖
```bash
pip install -r requirements.txt
```

### 3. 安装和配置Ollama

下载并安装Ollama：https://ollama.ai/

安装推荐的模型：
```bash
ollama pull llama3.1
```

确保Ollama服务正在运行：
```bash
ollama serve
```

### 4. 配置环境变量

复制环境配置文件：
```bash
cp .env.example .env
```

编辑 `.env` 文件，配置以下参数：
```
# Ollama配置
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1

# 新闻API（可选）
NEWS_API_KEY=your_api_key_here

# 服务器配置
FLASK_ENV=development
FLASK_DEBUG=True
PORT=5000
```

### 5. 启动系统
```bash
python app.py
```

访问 http://localhost:5000 查看报告

## 使用说明

### 网页界面
- 打开浏览器访问 http://localhost:5000
- 点击"刷新报告"加载最新报告
- 点击"重新分析"触发新的新闻分析
- 使用行业标签筛选不同行业的报告

### 手动分析
```bash
# 进入Python环境
python -c "
from app.news_analyzer import NewsAnalyzer
from app.ollama_client import OllamaClient

client = OllamaClient()
analyzer = NewsAnalyzer(client)
analyzer.analyze_daily_news()
"
```

## 配置说明

### RSS新闻源配置
编辑 `config/rss_feeds.json` 添加或修改新闻源：

```json
{
  "technology": [
    "https://techcrunch.com/feed/",
    "https://www.theverge.com/rss/index.xml"
  ],
  "finance": [
    "https://feeds.bloomberg.com/markets/news.rss"
  ]
}
```

### 支持的行业
- `technology` - 科技
- `finance` - 金融  
- `healthcare` - 医疗
- `automotive` - 汽车
- `energy` - 能源
- `general` - 综合新闻

## 定时任务

系统默认每天上午8点自动分析新闻。可以修改 `app.py` 中的定时设置：

```python
schedule.every().day.at("08:00").do(news_analyzer.analyze_daily_news)
```

## 数据存储

- 原始新闻数据：`data/news_YYYY-MM-DD.json`
- 分析报告：`reports/reports_YYYY-MM-DD.json`

## 故障排除

### Ollama连接问题
1. 确认Ollama服务正在运行：`ollama serve`
2. 检查端口是否正确（默认11434）
3. 确认模型已下载：`ollama list`

### 新闻获取问题
1. 检查网络连接
2. 验证RSS源是否可访问
3. 考虑配置News API密钥以获取更多新闻源

### 内存不足
如果分析时出现内存问题，可以：
1. 减少每次分析的新闻数量
2. 使用更小的Ollama模型
3. 增加系统内存

## API接口

- `GET /api/reports` - 获取所有报告
- `GET /api/reports/<industry>` - 获取特定行业报告  
- `GET /api/analyze` - 触发新闻分析

## 扩展功能

### 添加新行业
1. 在 `config/rss_feeds.json` 中添加新行业的RSS源
2. 在 `app/news_analyzer.py` 的 `industries` 列表中添加行业名称
3. 在前端 `templates/index.html` 中添加对应的标签

### 集成其他模型
修改 `app/ollama_client.py` 中的 `OllamaClient` 类以支持其他AI模型服务。

## 许可证

MIT License