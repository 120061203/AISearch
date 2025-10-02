#!/usr/bin/env python3
"""
爬蟲測試腳本
"""

from database import DatabaseManager
from crawler import WebCrawler
import time

def test_crawler():
    """測試爬蟲功能"""
    print("=== 爬蟲功能測試 ===")

    # 初始化資料庫和爬蟲
    db_manager = DatabaseManager()
    crawler = WebCrawler(db_manager)

    # 添加測試URL
    test_urls = [
        'https://httpbin.org/html',  # 簡單的HTML頁面用於測試
        'https://example.com',
        'https://www.python.org'
    ]

    print(f"添加 {len(test_urls)} 個測試URL...")
    for url in test_urls:
        crawler.add_seed_urls([url])

    # 執行爬取
    print("開始爬取...")
    start_time = time.time()

    crawler.crawl_from_queue(max_pages=3)

    end_time = time.time()

    # 顯示結果
    print("\n=== 爬取結果 ===")
    stats = crawler.get_crawler_stats()
    for key, value in stats.items():
        print(f"{key}: {value}")

    print(f"\n爬取耗時: {end_time - start_time:.2f} 秒")

    # 測試搜尋功能
    print("\n=== 搜尋測試 ===")
    from search import SearchEngine
    search_engine = SearchEngine(db_manager)

    test_queries = ['python', 'html', 'web']
    for query in test_queries:
        results = search_engine.search(query, limit=2)
        print(f"\n搜尋 '{query}' 找到 {len(results)} 個結果")
        for result in results:
            print(f"  - {result['title'][:50]}...")

if __name__ == "__main__":
    test_crawler()
