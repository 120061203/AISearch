import os
from dotenv import load_dotenv

# 載入環境變數
load_dotenv()

class Config:
    """應用程式配置"""

    # 資料庫配置
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'search_engine.db')

    # 爬蟲配置
    CRAWLER_USER_AGENT = os.getenv('CRAWLER_USER_AGENT', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    CRAWLER_DELAY = float(os.getenv('CRAWLER_DELAY', '1.0'))  # 請求間隔秒數
    CRAWLER_TIMEOUT = int(os.getenv('CRAWLER_TIMEOUT', '10'))  # 請求超時秒數
    MAX_CRAWL_DEPTH = int(os.getenv('MAX_CRAWL_DEPTH', '2'))  # 最大爬取深度
    MAX_PAGES_PER_DOMAIN = int(os.getenv('MAX_PAGES_PER_DOMAIN', '50'))  # 每個域名最大頁面數

    # 搜尋配置
    MAX_SEARCH_RESULTS = int(os.getenv('MAX_SEARCH_RESULTS', '20'))  # 最大搜尋結果數
    SEARCH_MIN_WORD_LENGTH = int(os.getenv('SEARCH_MIN_WORD_LENGTH', '2'))  # 最小搜尋詞長度

    # 伺服器配置
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', '5000'))
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'

    # 索引配置
    INDEX_BATCH_SIZE = int(os.getenv('INDEX_BATCH_SIZE', '100'))  # 索引批次大小

# 測試配置
class TestConfig(Config):
    """測試環境配置"""
    DATABASE_PATH = ':memory:'  # 使用記憶體資料庫進行測試
    DEBUG = True
