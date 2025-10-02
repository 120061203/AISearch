#!/usr/bin/env python3
"""
搜尋引擎完整演示
"""

import time
from database import DatabaseManager
from crawler import WebCrawler
from search import SearchEngine
from ai_rag import AIRAGInterface

def demo_crawler():
    """爬蟲功能演示"""
    print("\n" + "="*60)
    print("🕷️  爬蟲功能演示")
    print("="*60)

    db_manager = DatabaseManager()
    crawler = WebCrawler(db_manager)

    # 添加測試URL
    test_urls = [
        'https://httpbin.org/html',
        'https://example.com'
    ]

    print(f"添加 {len(test_urls)} 個測試URL...")
    crawler.add_seed_urls(test_urls)

    print("開始爬取...")
    crawler.crawl_from_queue(max_pages=2)

    stats = crawler.get_crawler_stats()
    print("\n爬取統計:")
    for key, value in stats.items():
        print(f"  {key}: {value}")

    return db_manager

def demo_search(db_manager):
    """搜尋功能演示"""
    print("\n" + "="*60)
    print("🔍 搜尋功能演示")
    print("="*60)

    search_engine = SearchEngine(db_manager)

    test_queries = [
        'html',
        'web',
        'python programming'
    ]

    for query in test_queries:
        print(f"\n搜尋: '{query}'")
        results = search_engine.search(query, limit=2)

        if results:
            print(f"找到 {len(results)} 個結果:")
            for i, result in enumerate(results, 1):
                print(f"  {i}. {result['title'][:50]}...")
                print(f"     URL: {result['url']}")
                print(f"     相關性: {result['relevance_score']:.2f}")
        else:
            print("  沒有找到結果")

def demo_ai_rag(db_manager):
    """AI/RAG功能演示"""
    print("\n" + "="*60)
    print("🤖 AI/RAG功能演示")
    print("="*60)

    ai_rag = AIRAGInterface(db_manager)

    # 初始化AI模型
    ai_rag.initialize_ai_models()

    # 語意搜尋演示
    print("\n語意搜尋測試:")
    semantic_results = ai_rag.semantic_search("網路爬蟲", limit=2)
    for i, result in enumerate(semantic_results, 1):
        print(f"  {i}. {result['title'][:50]}...")
        print(f"     語意分數: {result.get('semantic_score', 0):.2f}")

    # RAG問答演示
    print("\nRAG問答測試:")
    rag_result = ai_rag.rag_search("什麼是搜尋引擎？")
    print(f"問題: {rag_result['query']}")
    print(f"回答: {rag_result['answer'][:200]}...")

def demo_statistics(db_manager):
    """統計功能演示"""
    print("\n" + "="*60)
    print("📊 統計功能演示")
    print("="*60)

    # 資料庫統計
    db_stats = db_manager.get_statistics()
    print("資料庫統計:")
    for key, value in db_stats.items():
        print(f"  {key}: {value}")

    # 搜尋統計
    search_engine = SearchEngine(db_manager)
    search_stats = search_engine.get_search_stats()
    print("\n搜尋統計:")
    print(f"  總搜尋次數: {search_stats['total_searches']}")
    print(f"  今日搜尋次數: {search_stats['today_searches']}")
    print("  熱門搜尋:")
    for query in search_stats['popular_queries']:
        print(f"    {query['query']}: {query['count']} 次")

    # AI統計
    ai_rag = AIRAGInterface(db_manager)
    ai_stats = ai_rag.get_ai_stats()
    print("\nAI統計:")
    for key, value in ai_stats.items():
        print(f"  {key}: {value}")

def main():
    """主演示函數"""
    print("🚀 AI 搜尋引擎完整功能演示")
    print("這將展示搜尋引擎的所有核心功能")

    try:
        # 1. 爬蟲演示
        db_manager = demo_crawler()

        # 2. 搜尋演示
        demo_search(db_manager)

        # 3. AI/RAG演示
        demo_ai_rag(db_manager)

        # 4. 統計演示
        demo_statistics(db_manager)

        print("\n" + "="*60)
        print("✅ 演示完成！")
        print("="*60)
        print("您現在可以：")
        print("1. 運行 'python start.py' 啟動Web界面")
        print("2. 運行 'python main.py interactive' 進行互動式搜尋")
        print("3. 添加更多URL進行爬取")
        print("4. 整合真實的AI模型（如OpenAI）")

    except Exception as e:
        print(f"演示過程中發生錯誤: {e}")
        print("請確保已正確安裝所有依賴套件")

if __name__ == "__main__":
    main()
