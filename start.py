#!/usr/bin/env python3
"""
搜尋引擎啟動腳本
"""

import os
import sys
import subprocess
from pathlib import Path

def check_requirements():
    """檢查依賴是否已安裝"""
    try:
        import flask
        import requests
        import bs4
        print("✓ 依賴套件檢查通過")
        return True
    except ImportError as e:
        print(f"✗ 缺少依賴套件: {e}")
        print("請運行: pip install -r requirements.txt")
        return False

def check_database():
    """檢查資料庫是否已初始化"""
    db_path = Path('search_engine.db')
    if db_path.exists():
        print("✓ 資料庫已存在")
        return True
    else:
        print("! 資料庫不存在")
        response = input("是否要初始化資料庫？(y/N): ")
        if response.lower() == 'y':
            os.system('python init_db.py')
            return True
        return False

def start_web_server():
    """啟動Web服務"""
    print("啟動搜尋引擎Web服務...")
    print("訪問 http://localhost:5001 開始使用")
    print("按 Ctrl+C 停止服務")

    try:
        from web_app import app
        app.run(host='0.0.0.0', port=5001, debug=True)
    except KeyboardInterrupt:
        print("\n搜尋引擎服務已停止")
    except Exception as e:
        print(f"啟動失敗: {e}")

def start_crawler():
    """啟動爬蟲"""
    print("啟動爬蟲...")
    os.system('python test_crawler.py')

def start_search():
    """啟動互動式搜尋"""
    print("啟動互動式搜尋...")
    os.system('python main.py interactive')

def show_menu():
    """顯示主選單"""
    print("\n" + "="*50)
    print("        AI 搜尋引擎")
    print("="*50)
    print("1. 啟動Web服務 (推薦)")
    print("2. 運行爬蟲演示")
    print("3. 互動式搜尋")
    print("4. 初始化資料庫")
    print("5. 查看統計資訊")
    print("6. 退出")
    print("="*50)

def main():
    """主函數"""
    # 檢查Python版本
    if sys.version_info < (3, 7):
        print("需要Python 3.7或更高版本")
        sys.exit(1)

    # 檢查虛擬環境
    if not Path('venv').exists():
        print("未找到虛擬環境，創建中...")
        os.system('python3 -m venv venv')
        print("請激活虛擬環境並安裝依賴:")
        print("source venv/bin/activate")
        print("pip install -r requirements.txt")
        sys.exit(1)

    # 檢查依賴
    if not check_requirements():
        sys.exit(1)

    while True:
        show_menu()
        choice = input("請選擇 (1-6): ").strip()

        if choice == '1':
            if check_database():
                start_web_server()
        elif choice == '2':
            if check_database():
                start_crawler()
        elif choice == '3':
            if check_database():
                start_search()
        elif choice == '4':
            os.system('python init_db.py')
        elif choice == '5':
            if check_database():
                os.system('python main.py stats')
        elif choice == '6':
            print("再見!")
            break
        else:
            print("無效選擇，請重新輸入")

if __name__ == "__main__":
    main()
