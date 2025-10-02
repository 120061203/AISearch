#!/usr/bin/env python3
"""
搜尋功能測試腳本
"""

from database import DatabaseManager
from search import SearchEngine

def test_search():
    """測試搜尋功能"""
    print("=== 搜尋功能測試 ===")

    # 初始化
    db_manager = DatabaseManager()
    search_engine = SearchEngine(db_manager)

    # 測試搜尋建議
    print("\n1. 搜尋建議測試")
    suggestions = search_engine.get_search_suggestions('py')
    print(f"以 'py' 開頭的建議: {suggestions[:5]}")

    # 測試熱門搜尋
    print("\n2. 熱門搜尋測試")
    popular = search_engine.get_popular_searches(3)
    print("熱門搜尋:")
    for item in popular:
        print(f"  {item['query']}: {item['count']} 次")

    # 測試搜尋統計
    print("\n3. 搜尋統計測試")
    stats = search_engine.get_search_stats()
    print(f"總搜尋次數: {stats['total_searches']}")
    print(f"今日搜尋次數: {stats['today_searches']}")
    print("熱門查詢:")
    for query in stats['popular_queries']:
        print(f"  {query['query']}: {query['count']} 次")

    # 互動式搜尋測試
    print("\n4. 互動式搜尋測試")
    print("輸入一些測試查詢 (輸入 'quit' 退出):")

    test_queries = ['python', 'web crawler', 'search engine', 'database']

    for query in test_queries:
        print(f"\n搜尋: '{query}'")
        results = search_engine.search(query, limit=2)

        if results:
            print(f"找到 {len(results)} 個結果:")
            for i, result in enumerate(results, 1):
                print(f"  {i}. {result['title']}")
                print(f"     URL: {result['url']}")
                print(f"     相關性: {result['relevance_score']:.2f}")
        else:
            print("  沒有找到結果")

    print("\n搜尋功能測試完成！")

if __name__ == "__main__":
    test_search()
