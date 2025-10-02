#!/usr/bin/env python3
import sqlite3

db = sqlite3.connect('search_engine.db')
db.row_factory = sqlite3.Row

# 統計
pages = db.execute('SELECT COUNT(*) as cnt FROM web_pages').fetchone()
queue = db.execute('SELECT COUNT(*) as cnt FROM crawler_queue').fetchone()

print(f"已爬取頁面數: {pages['cnt']}")
print(f"爬蟲隊列數: {queue['cnt']}\n")

# 列出所有頁面
if pages['cnt'] > 0:
    print("=== 已爬取的頁面 ===")
    rows = db.execute('SELECT url, title, last_crawled FROM web_pages ORDER BY last_crawled DESC').fetchall()
    for i, row in enumerate(rows, 1):
        print(f"\n{i}. {row['title']}")
        print(f"   {row['url']}")
        print(f"   {row['last_crawled']}")
else:
    print("資料庫是空的，還沒有爬取任何頁面")
    print("執行 'python3 main.py crawl' 開始爬取")
