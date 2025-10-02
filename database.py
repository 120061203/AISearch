import sqlite3
import json
import hashlib
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from config import Config

class DatabaseManager:
    """資料庫管理器"""

    def __init__(self, db_path: str = Config.DATABASE_PATH):
        self.db_path = db_path
        self.connection = None
        self.init_database()

    def get_connection(self) -> sqlite3.Connection:
        """獲取資料庫連接"""
        if self.connection is None:
            self.connection = sqlite3.Connection(self.db_path)
            self.connection.row_factory = sqlite3.Row  # 使查詢結果可以像字典一樣訪問
        return self.connection

    def init_database(self):
        """初始化資料庫表結構"""
        conn = self.get_connection()

        # 創建網頁表
        conn.execute('''
            CREATE TABLE IF NOT EXISTS web_pages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                title TEXT,
                content TEXT,
                description TEXT,
                keywords TEXT,
                last_crawled DATETIME,
                status_code INTEGER,
                content_hash TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 創建索引表
        conn.execute('''
            CREATE TABLE IF NOT EXISTS index_table (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT NOT NULL,
                page_id INTEGER NOT NULL,
                frequency INTEGER DEFAULT 1,
                positions TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (page_id) REFERENCES web_pages (id)
            )
        ''')

        # 創建爬蟲隊列表
        conn.execute('''
            CREATE TABLE IF NOT EXISTS crawler_queue (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                priority INTEGER DEFAULT 1,
                status TEXT DEFAULT 'pending',
                depth INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                processed_at DATETIME
            )
        ''')

        # 創建搜尋歷史表
        conn.execute('''
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                results_count INTEGER,
                searched_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT
            )
        ''')

        # 創建索引
        conn.execute('CREATE INDEX IF NOT EXISTS idx_web_pages_url ON web_pages(url)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_web_pages_last_crawled ON web_pages(last_crawled)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_index_word ON index_table(word)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_index_page_id ON index_table(page_id)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_crawler_queue_status ON crawler_queue(status)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_crawler_queue_priority ON crawler_queue(priority DESC)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_search_history_searched_at ON search_history(searched_at)')

        conn.commit()

    def save_web_page(self, url: str, title: str, content: str,
                     description: str = None, keywords: str = None,
                     status_code: int = 200) -> int:
        """保存網頁到資料庫"""
        conn = self.get_connection()

        # 計算內容雜湊
        content_hash = hashlib.md5(content.encode()).hexdigest()

        # 檢查是否已存在
        existing = conn.execute(
            'SELECT id, content_hash FROM web_pages WHERE url = ?',
            (url,)
        ).fetchone()

        if existing and existing['content_hash'] == content_hash:
            # 內容未變，更新爬取時間
            conn.execute(
                'UPDATE web_pages SET last_crawled = ?, updated_at = ? WHERE id = ?',
                (datetime.now(), datetime.now(), existing['id'])
            )
            conn.commit()
            return existing['id']

        # 插入或更新網頁
        now = datetime.now()
        if existing:
            # 更新現有記錄
            conn.execute('''
                UPDATE web_pages
                SET title = ?, content = ?, description = ?, keywords = ?,
                    last_crawled = ?, status_code = ?, content_hash = ?, updated_at = ?
                WHERE id = ?
            ''', (title, content, description, keywords, now, status_code, content_hash, now, existing['id']))
            page_id = existing['id']
        else:
            # 插入新記錄
            cursor = conn.execute('''
                INSERT INTO web_pages (url, title, content, description, keywords,
                                    last_crawled, status_code, content_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (url, title, content, description, keywords, now, status_code, content_hash))
            page_id = cursor.lastrowid

        conn.commit()
        return page_id

    def get_web_page(self, page_id: int) -> Optional[Dict]:
        """根據ID獲取網頁"""
        conn = self.get_connection()
        row = conn.execute('SELECT * FROM web_pages WHERE id = ?', (page_id,)).fetchone()
        return dict(row) if row else None

    def get_web_page_by_url(self, url: str) -> Optional[Dict]:
        """根據URL獲取網頁"""
        conn = self.get_connection()
        row = conn.execute('SELECT * FROM web_pages WHERE url = ?', (url,)).fetchone()
        return dict(row) if row else None

    def update_index(self, page_id: int, word_frequencies: Dict[str, int],
                    word_positions: Dict[str, List[int]] = None):
        """更新網頁的索引"""
        conn = self.get_connection()

        # 刪除現有的索引
        conn.execute('DELETE FROM index_table WHERE page_id = ?', (page_id,))

        # 插入新的索引
        for word, frequency in word_frequencies.items():
            positions = json.dumps(word_positions.get(word, [])) if word_positions else None
            conn.execute('''
                INSERT INTO index_table (word, page_id, frequency, positions)
                VALUES (?, ?, ?, ?)
            ''', (word, page_id, frequency, positions))

        conn.commit()

    def search_by_keywords(self, keywords: List[str], limit: int = Config.MAX_SEARCH_RESULTS) -> List[Dict]:
        """根據關鍵字搜尋"""
        conn = self.get_connection()

        # 構建查詢
        placeholders = ','.join(['?'] * len(keywords))
        query = f'''
            SELECT wp.*, SUM(it.frequency) as total_frequency
            FROM web_pages wp
            JOIN index_table it ON wp.id = it.page_id
            WHERE it.word IN ({placeholders})
            GROUP BY wp.id
            ORDER BY total_frequency DESC, wp.last_crawled DESC
            LIMIT ?
        '''

        rows = conn.execute(query, keywords + [limit]).fetchall()
        return [dict(row) for row in rows]

    def add_to_crawler_queue(self, url: str, priority: int = 1, depth: int = 0):
        """添加到爬蟲隊列"""
        conn = self.get_connection()

        try:
            conn.execute('''
                INSERT INTO crawler_queue (url, priority, depth)
                VALUES (?, ?, ?)
            ''', (url, priority, depth))
            conn.commit()
        except sqlite3.IntegrityError:
            # URL已存在，更新優先級和深度
            conn.execute('''
                UPDATE crawler_queue
                SET priority = ?, depth = ?, processed_at = NULL, status = 'pending'
                WHERE url = ?
            ''', (priority, depth, url))
            conn.commit()

    def get_next_crawl_url(self) -> Optional[Dict]:
        """獲取下一個要爬取的URL"""
        conn = self.get_connection()

        row = conn.execute('''
            SELECT * FROM crawler_queue
            WHERE status = 'pending'
            ORDER BY priority DESC, created_at ASC
            LIMIT 1
        ''').fetchone()

        return dict(row) if row else None

    def mark_crawl_complete(self, url: str):
        """標記爬取完成"""
        conn = self.get_connection()

        conn.execute('''
            UPDATE crawler_queue
            SET status = 'completed', processed_at = ?
            WHERE url = ?
        ''', (datetime.now(), url))

        conn.commit()

    def mark_crawl_failed(self, url: str):
        """標記爬取失敗"""
        conn = self.get_connection()

        conn.execute('''
            UPDATE crawler_queue
            SET status = 'failed', processed_at = ?
            WHERE url = ?
        ''', (datetime.now(), url))

        conn.commit()

    def record_search(self, query: str, results_count: int, ip_address: str = None):
        """記錄搜尋歷史"""
        conn = self.get_connection()

        conn.execute('''
            INSERT INTO search_history (query, results_count, ip_address)
            VALUES (?, ?, ?)
        ''', (query, results_count, ip_address))

        conn.commit()

    def get_statistics(self) -> Dict:
        """獲取統計資訊"""
        conn = self.get_connection()

        stats = {}
        for table in ['web_pages', 'index_table', 'crawler_queue', 'search_history']:
            row = conn.execute(f'SELECT COUNT(*) as count FROM {table}').fetchone()
            stats[f'{table}_count'] = row['count']

        return stats

    def close(self):
        """關閉資料庫連接"""
        if self.connection:
            self.connection.close()
            self.connection = None
