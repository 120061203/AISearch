import re
from typing import List, Dict, Tuple
from database import DatabaseManager
from config import Config

class SearchEngine:
    """搜尋引擎"""

    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def _tokenize_query(self, query: str) -> List[str]:
        """將查詢語句分詞"""
        # 簡單的分詞處理
        words = re.findall(r'\b\w+\b', query.lower())
        return [word for word in words if len(word) >= Config.SEARCH_MIN_WORD_LENGTH]

    def _calculate_relevance_score(self, page: Dict, query_words: List[str]) -> float:
        """計算相關性分數"""
        title = (page.get('title', '') or '').lower()
        content = (page.get('content', '') or '').lower()

        score = 0.0

        for word in query_words:
            # 標題中的詞權重更高
            title_matches = len(re.findall(r'\b' + re.escape(word) + r'\b', title))
            content_matches = len(re.findall(r'\b' + re.escape(word) + r'\b', content))

            score += title_matches * 3.0 + content_matches * 1.0

        # 考慮總詞頻
        total_frequency = page.get('total_frequency', 0)
        score += total_frequency * 0.1

        return score

    def search(self, query: str, limit: int = Config.MAX_SEARCH_RESULTS) -> List[Dict]:
        """執行搜尋"""
        if not query.strip():
            return []

        # 記錄搜尋歷史
        self.db_manager.record_search(query, 0)

        # 分詞
        query_words = self._tokenize_query(query)

        if not query_words:
            return []

        # 從資料庫搜尋
        pages = self.db_manager.search_by_keywords(query_words, limit * 2)  # 獲取更多結果再排序

        # 計算相關性並排序
        for page in pages:
            page['relevance_score'] = self._calculate_relevance_score(page, query_words)

        # 按相關性排序
        pages.sort(key=lambda x: x['relevance_score'], reverse=True)

        # 限制結果數量
        results = pages[:limit]

        # 更新搜尋歷史
        self.db_manager.record_search(query, len(results))

        return results

    def get_search_suggestions(self, partial_query: str, limit: int = 5) -> List[str]:
        """獲取搜尋建議"""
        if not partial_query.strip():
            return []

        conn = self.db_manager.get_connection()

        # 從索引表中查找以partial_query開頭的詞
        rows = conn.execute('''
            SELECT DISTINCT word
            FROM index_table
            WHERE word LIKE ?
            ORDER BY word
            LIMIT ?
        ''', (partial_query.lower() + '%', limit)).fetchall()

        return [row['word'] for row in rows]

    def get_popular_searches(self, limit: int = 10) -> List[Dict]:
        """獲取熱門搜尋"""
        conn = self.db_manager.get_connection()

        rows = conn.execute('''
            SELECT query, COUNT(*) as count
            FROM search_history
            GROUP BY query
            ORDER BY count DESC
            LIMIT ?
        ''', (limit,)).fetchall()

        return [dict(row) for row in rows]

    def get_search_stats(self) -> Dict:
        """獲取搜尋統計"""
        conn = self.db_manager.get_connection()

        # 總搜尋次數
        total_searches = conn.execute('SELECT COUNT(*) FROM search_history').fetchone()[0]

        # 今日搜尋次數
        today = conn.execute('''
            SELECT COUNT(*) FROM search_history
            WHERE DATE(searched_at) = DATE('now')
        ''').fetchone()[0]

        # 熱門搜尋詞
        popular_queries = conn.execute('''
            SELECT query, COUNT(*) as count
            FROM search_history
            GROUP BY query
            ORDER BY count DESC
            LIMIT 5
        ''').fetchall()

        return {
            'total_searches': total_searches,
            'today_searches': today,
            'popular_queries': [dict(row) for row in popular_queries]
        }
