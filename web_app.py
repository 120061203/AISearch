from flask import Flask, render_template, request, jsonify
from database import DatabaseManager
from search import SearchEngine
from ai_rag import AIRAGInterface

app = Flask(__name__)

# 初始化核心組件
db_manager = DatabaseManager()
search_engine = SearchEngine(db_manager)
ai_rag = AIRAGInterface(db_manager)

@app.route('/')
def index():
    """首頁"""
    return render_template('index.html')

@app.route('/search', methods=['GET'])
def search():
    """搜尋接口"""
    query = request.args.get('q', '')
    search_type = request.args.get('type', 'keyword')  # keyword, semantic, rag

    if not query:
        return jsonify({'error': '請提供搜尋查詢'})

    try:
        if search_type == 'semantic':
            results = ai_rag.semantic_search(query)
        elif search_type == 'rag':
            rag_result = ai_rag.rag_search(query)
            return jsonify(rag_result)
        else:
            results = search_engine.search(query)

        return jsonify({
            'query': query,
            'results': results,
            'total': len(results)
        })

    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/stats')
def stats():
    """統計資訊"""
    try:
        db_stats = db_manager.get_statistics()
        search_stats = search_engine.get_search_stats()
        ai_stats = ai_rag.get_ai_stats()

        return jsonify({
            'database': db_stats,
            'search': search_stats,
            'ai': ai_stats
        })

    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/crawl', methods=['POST'])
def crawl():
    """爬蟲接口"""
    data = request.get_json()
    url = data.get('url')
    max_pages = data.get('max_pages', 5)

    if not url:
        return jsonify({'error': '請提供URL'})

    try:
        from crawler import WebCrawler
        crawler = WebCrawler(db_manager)

        # 添加URL到隊列
        crawler.add_seed_urls([url])

        # 執行爬取
        crawler.crawl_from_queue(max_pages=max_pages)

        stats = crawler.get_crawler_stats()

        return jsonify({
            'message': f'成功爬取 {stats["crawled_count"]} 個頁面',
            'stats': stats
        })

    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    import sys
    port = 5000
    
    # 檢查命令列參數是否指定了端口
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("無效的端口號，使用預設端口 5000")
    
    print("啟動搜尋引擎Web服務...")
    print(f"訪問 http://localhost:{port} 開始使用")
    print("按 Ctrl+C 停止服務")
    
    try:
        app.run(host='0.0.0.0', port=port, debug=True)
    except KeyboardInterrupt:
        print("\n搜尋引擎服務已停止")
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"端口 {port} 已被佔用。請嘗試其他端口：")
            print(f"python web_app.py {port + 1}")
        else:
            print(f"啟動失敗: {e}")
