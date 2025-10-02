# AI 搜尋引擎

一個使用Python構建的簡單搜尋引擎，支援網頁爬取、索引和搜尋功能。為未來整合AI和RAG功能做好準備。

## ✨ 功能特性

- 🕷️ **網頁爬蟲**: 使用requests和BeautifulSoup爬取網頁
- 📊 **資料庫存儲**: 使用SQLite存儲網頁內容和索引
- 🔍 **全文搜尋**: 支援基於關鍵字的搜尋功能
- 🤖 **AI就緒**: 預留AI和RAG功能接口
- 📈 **統計功能**: 提供爬取和搜尋統計
- 🔮 **語意搜尋**: 支援向量化的語意搜尋（未來功能）
- 📝 **RAG功能**: 基於檢索的生成式問答（未來功能）
- 🌐 **Web界面**: 提供美觀的瀏覽器界面

## 🚀 快速開始

### 1. 環境設定

```bash
# 克隆專案
git clone <repository-url>
cd AISearch

# 創建虛擬環境
python3 -m venv venv

# 激活虛擬環境
source venv/bin/activate  # macOS/Linux
# 或
venv\Scripts\activate     # Windows

# 安裝依賴
pip install -r requirements.txt
```

### 2. 初始化資料庫

```bash
python init_db.py
```

### 3. 運行演示

```bash
python demo.py
```

### 4. 啟動Web界面

```bash
python start.py
```

然後訪問 http://localhost:5000

## 📋 使用方法

### 命令列工具

```bash
# 互動式搜尋
python main.py interactive

# 運行爬蟲
python main.py crawl

# 查看統計
python main.py stats

# 測試爬蟲
python test_crawler.py

# 測試搜尋
python test_search.py
```

### Web界面

1. 啟動Web服務：`python start.py`
2. 訪問 http://localhost:5000
3. 選擇搜尋類型：
   - **關鍵字搜尋**: 傳統的基於關鍵字搜尋
   - **語意搜尋**: 基於語意的搜尋（模擬）
   - **RAG問答**: 基於檢索的生成式問答

## 🔧 配置

編輯 `.env` 文件來自訂配置：

```env
# 資料庫
DATABASE_PATH=search_engine.db

# 爬蟲設定
CRAWLER_DELAY=1.0
CRAWLER_TIMEOUT=10
MAX_CRAWL_DEPTH=2

# 搜尋設定
MAX_SEARCH_RESULTS=20
SEARCH_MIN_WORD_LENGTH=2

# Web服務
HOST=0.0.0.0
PORT=5000
DEBUG=false
```

## 📊 資料庫架構

### 主要表結構

1. **web_pages**: 存儲爬取的網頁資訊
   - `id`: 主鍵
   - `url`: 網頁URL（唯一）
   - `title`: 網頁標題
   - `content`: 網頁內容
   - `description`: 網頁描述
   - `keywords`: 關鍵字
   - `last_crawled`: 最後爬取時間
   - `status_code`: HTTP狀態碼

2. **index_table**: 搜尋索引表
   - `word`: 詞彙
   - `page_id`: 對應的網頁ID
   - `frequency`: 詞頻
   - `positions`: 詞位置資訊

3. **crawler_queue**: 爬蟲隊列表
   - `url`: 要爬取的URL
   - `priority`: 優先級
   - `status`: 狀態
   - `depth`: 爬取深度

4. **search_history**: 搜尋歷史
   - `query`: 搜尋查詢
   - `results_count`: 結果數量
   - `searched_at`: 搜尋時間

## 🔮 未來擴展

### AI整合
- 整合OpenAI GPT進行語意搜尋
- 實現RAG（Retrieval-Augmented Generation）
- 添加向量搜尋功能
- 支援本地和雲端LLM模型

### 進階功能
- 分散式爬蟲
- 網頁快取機制
- 搜尋結果排序優化
- RESTful API接口
- 管理後台

### 效能優化
- 全文搜尋引擎（Elasticsearch）
- 記憶體索引快取
- 非同步爬蟲
- 向量資料庫整合

## 🛠️ 架構說明

```
AISearch/
├── main.py           # 主程式入口
├── start.py          # 啟動腳本
├── demo.py           # 完整演示
├── config.py         # 配置管理
├── database.py       # 資料庫操作
├── crawler.py        # 網頁爬蟲
├── search.py         # 搜尋引擎
├── ai_rag.py         # AI/RAG接口
├── web_app.py        # Flask Web應用
├── init_db.py        # 資料庫初始化
├── test_*.py         # 測試腳本
├── templates/        # HTML模板
├── requirements.txt  # 依賴套件
├── .env.example      # 環境變數範例
└── README.md         # 說明文件
```

## 📈 統計功能

系統提供詳細的統計資訊：

- 資料庫統計：網頁數量、索引數量等
- 搜尋統計：總搜尋次數、熱門搜尋等
- 爬蟲統計：已爬取頁面、隊列狀態等
- AI統計：模型狀態、向量存儲大小等

## 🤝 貢獻

歡迎提交Issue和Pull Request！

## 📄 授權

MIT License

## 👨‍💻 作者

由AI協助開發的搜尋引擎專案

## 資料庫架構

### 主要表結構

1. **web_pages**: 存儲爬取的網頁資訊
   - `id`: 主鍵
   - `url`: 網頁URL（唯一）
   - `title`: 網頁標題
   - `content`: 網頁內容
   - `description`: 網頁描述
   - `keywords`: 關鍵字
   - `last_crawled`: 最後爬取時間
   - `status_code`: HTTP狀態碼
   - `content_hash`: 內容雜湊值

2. **index_table**: 搜尋索引表
   - `id`: 主鍵
   - `word`: 詞彙
   - `page_id`: 對應的網頁ID
   - `frequency`: 詞頻
   - `positions`: 詞位置資訊

3. **crawler_queue**: 爬蟲隊列表
   - `id`: 主鍵
   - `url`: 要爬取的URL
   - `priority`: 優先級
   - `status`: 狀態（pending/completed/failed）
   - `depth`: 爬取深度

4. **search_history**: 搜尋歷史
   - `id`: 主鍵
   - `query`: 搜尋查詢
   - `results_count`: 結果數量
   - `searched_at`: 搜尋時間

## 安裝和設定

### 1. 安裝依賴

```bash
pip install -r requirements.txt
```

### 2. 環境變數設定（可選）

創建 `.env` 文件：

```env
DATABASE_PATH=search_engine.db
CRAWLER_DELAY=1.0
CRAWLER_TIMEOUT=10
MAX_CRAWL_DEPTH=2
MAX_SEARCH_RESULTS=20
DEBUG=true
```

## 使用方法

### 基本使用

```bash
# 互動式搜尋
python main.py interactive

# 運行爬蟲演示
python main.py crawl

# 運行搜尋演示
python main.py search

# 顯示統計資訊
python main.py stats
```

### 程式化使用

```python
from database import DatabaseManager
from crawler import WebCrawler
from search import SearchEngine

# 初始化
db_manager = DatabaseManager()
crawler = WebCrawler(db_manager)
search_engine = SearchEngine(db_manager)

# 添加種子URL
crawler.add_seed_urls(['https://example.com'])

# 爬取網頁
crawler.crawl_from_queue(max_pages=10)

# 搜尋
results = search_engine.search('python programming')
for result in results:
    print(f"標題: {result['title']}")
    print(f"URL: {result['url']}")
```

## 未來擴展

### AI整合
- 整合OpenAI GPT進行語意搜尋
- 實現RAG（Retrieval-Augmented Generation）
- 添加向量搜尋功能

### 進階功能
- 分散式爬蟲
- 網頁快取機制
- 搜尋結果排序優化
- 用戶界面（Web UI）

### 效能優化
- 全文搜尋引擎（Elasticsearch）
- 記憶體索引快取
- 非同步爬蟲

## 架構說明

```
AISearch/
├── main.py           # 主程式入口
├── config.py         # 配置管理
├── database.py       # 資料庫操作
├── crawler.py        # 網頁爬蟲
├── search.py         # 搜尋引擎
├── requirements.txt  # 依賴套件
└── README.md         # 說明文件
```

## 授權

MIT License

## 貢獻

歡迎提交Issue和Pull Request！
