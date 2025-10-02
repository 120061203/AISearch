#!/usr/bin/env python3
"""
資料庫初始化腳本
"""

from database import DatabaseManager
import os

def init_database():
    """初始化資料庫"""
    print("=== 初始化資料庫 ===")

    # 檢查是否已存在資料庫文件
    db_path = 'search_engine.db'
    if os.path.exists(db_path):
        print(f"發現現有資料庫文件: {db_path}")
        response = input("是否要重新初始化？(y/N): ")
        if response.lower() != 'y':
            print("取消初始化")
            return

        # 備份現有資料庫
        backup_path = f"{db_path}.backup"
        os.rename(db_path, backup_path)
        print(f"現有資料庫已備份為: {backup_path}")

    # 初始化資料庫
    db_manager = DatabaseManager(db_path)

    print("資料庫初始化完成！")

    # 顯示統計
    stats = db_manager.get_statistics()
    print("\n初始統計:")
    for key, value in stats.items():
        print(f"  {key}: {value}")

    print("\n資料庫準備就緒！")
    print("您可以運行以下命令開始使用:")
    print("  python main.py crawl       - 運行爬蟲")
    print("  python main.py interactive - 互動式搜尋")

if __name__ == "__main__":
    init_database()
