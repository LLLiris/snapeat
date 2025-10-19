#!/usr/bin/env python3
"""
检查数据库表结构
"""
import psycopg2

def check_table_structure():
    """检查nutrition_database表结构"""
    try:
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            database='nutrimind',
            user='nutrimind_user',
            password='nutrimind_pass'
        )
        cursor = conn.cursor()
        
        # 查询表结构
        cursor.execute("""
            SELECT column_name, data_type, is_nullable 
            FROM information_schema.columns 
            WHERE table_name = 'nutrition_database' 
            ORDER BY ordinal_position;
        """)
        
        print("nutrition_database 表结构:")
        print("-" * 50)
        for row in cursor.fetchall():
            print(f"{row[0]}: {row[1]} (nullable: {row[2]})")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"检查表结构时出错: {e}")

if __name__ == "__main__":
    check_table_structure()