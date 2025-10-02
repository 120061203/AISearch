#!/usr/bin/env python3
"""
搜尋引擎主程式
"""

import sys
from database import DatabaseManager
from crawler import WebCrawler
from search import SearchEngine
from config import Config

def print_banner():
    """列印啟動橫幅"""
    print("=" * 50)
    print("        AI 搜尋引擎")
    print("        Powered by Python")
    print("=" * 50)

def demo_crawler():
    """演示爬蟲功能"""
    print("\n=== 爬蟲演示 ===")

    db_manager = DatabaseManager()
    crawler = WebCrawler(db_manager)

    # 添加一些種子URL進行測試
    seed_urls = [
        'https://www.python.org',
        'https://www.wikipedia.org',
        'https://github.com'
    ]

    print("添加種子URL...")
    crawler.add_seed_urls(seed_urls)

    print("開始爬取...")
    crawler.crawl_from_queue(max_pages=5)

    # 顯示統計資訊
    stats = crawler.get_crawler_stats()
    print("\n爬蟲統計:")
    for key, value in stats.items():
        print(f"  {key}: {value}")

def demo_search():
    """演示搜尋功能"""
    print("\n=== 搜尋演示 ===")

    db_manager = DatabaseManager()
    search_engine = SearchEngine(db_manager)

    # 測試搜尋
    test_queries = ['python', 'web', 'programming']

    for query in test_queries:
        print(f"\n搜尋: '{query}'")
        results = search_engine.search(query, limit=3)

        if results:
            for i, result in enumerate(results, 1):
                print(f"  {i}. {result['title']}")
                print(f"     URL: {result['url']}")
                print(f"     相關性分數: {result['relevance_score']:.2f}")
        else:
            print("  沒有找到相關結果")

def interactive_search():
    """互動式搜尋"""
    print("\n=== 互動式搜尋 ===")
    print("輸入 'quit' 或 'exit' 退出")

    db_manager = DatabaseManager()
    search_engine = SearchEngine(db_manager)

    while True:
        try:
            query = input("\n搜尋: ").strip()

            if query.lower() in ['quit', 'exit', 'q']:
                break

            if not query:
                continue

            results = search_engine.search(query)

            if results:
                print(f"\n找到 {len(results)} 個結果:")
                for i, result in enumerate(results, 1):
                    print(f"\n{i}. {result['title']}")
                    print(f"   URL: {result['url']}")
                    if result.get('description'):
                        print(f"   描述: {result['description'][:100]}...")
            else:
                print("沒有找到相關結果")

        except KeyboardInterrupt:
            print("\n再見!")
            break
        except Exception as e:
            print(f"錯誤: {e}")

def show_stats():
    """顯示統計資訊"""
    print("\n=== 統計資訊 ===")

    db_manager = DatabaseManager()
    stats = db_manager.get_statistics()

    print("資料庫統計:")
    for key, value in stats.items():
        print(f"  {key}: {value}")

    # 搜尋統計
    search_stats = SearchEngine(db_manager).get_search_stats()
    print("\n搜尋統計:")
    print(f"  總搜尋次數: {search_stats['total_searches']}")
    print(f"  今日搜尋次數: {search_stats['today_searches']}")
    print("  熱門搜尋:")
    for query in search_stats['popular_queries']:
        print(f"    {query['query']}: {query['count']} 次")

def main():
    """主函數"""
    print_banner()

    if len(sys.argv) > 1:
        command = sys.argv[1].lower()

        if command == 'crawl':
            demo_crawler()
        elif command == 'search':
            demo_search()
        elif command == 'interactive':
            interactive_search()
        elif command == 'stats':
            show_stats()
        else:
            print("可用命令:")
            print("  crawl       - 運行爬蟲演示")
            print("  search      - 運行搜尋演示")
            print("  interactive - 互動式搜尋")
            print("  stats       - 顯示統計資訊")
    else:
        print("歡迎使用AI搜尋引擎!")
        print("\n可用命令:")
        print("  python main.py crawl       - 運行爬蟲演示")
        print("  python main.py search      - 運行搜尋演示")
        print("  python main.py interactive - 互動式搜尋")
        print("  python main.py stats       - 顯示統計資訊")
        print("\n或者直接運行 python main.py interactive 開始互動式搜尋")

if __name__ == "__main__":
    main()
