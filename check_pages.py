#!/usr/bin/env python3
"""查詢已爬取的頁面"""

from database import DatabaseManager

def check_pages():
    db = DatabaseManager()
    conn = db.get_connection()
    
    # 查詢所有頁面
    pages = conn.execute('''
        SELECT url, title, last_crawled, status_code 
        FROM web_pages 
        ORDER BY last_crawled DESC
    ''').fetchall()
    
    print(f"=== 已爬取的頁面 ===")
    print(f"總共: {len(pages)} 個頁面\n")
    
    if len(pages) == 0:
        print("資料庫中還沒有爬取的頁面")
        print("\n建議執行: python3 main.py crawl")
    else:
        for i, page in enumerate(pages, 1):
            print(f"{i}. {page['title']}")
            print(f"   URL: {page['url']}")
            print(f"   狀態碼: {page['status_code']}")
            print(f"   爬取時間: {page['last_crawled']}")
            print()
    
    # 查詢爬蟲隊列
    queue = conn.execute('''
        SELECT url, status, priority, depth 
        FROM crawler_queue 
        ORDER BY priority DESC, created_at ASC
        LIMIT 10
    ''').fetchall()
    
    print(f"\n=== 爬蟲隊列 ===")
    print(f"總共: {conn.execute('SELECT COUNT(*) FROM crawler_queue').fetchone()[0]} 個URL\n")
    
    if len(queue) > 0:
        for i, item in enumerate(queue, 1):
            print(f"{i}. {item['url']}")
            print(f"   狀態: {item['status']} | 優先級: {item['priority']} | 深度: {item['depth']}")
            print()

if __name__ == "__main__":
    check_pages()
