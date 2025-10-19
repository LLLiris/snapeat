#!/usr/bin/env python3
"""
验证营养数据导入结果
"""
import psycopg2
from psycopg2.extras import RealDictCursor

def verify_import():
    """验证导入的数据"""
    try:
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            database='nutrimind',
            user='nutrimind_user',
            password='nutrimind_pass'
        )
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # 检查总记录数
        cursor.execute("SELECT COUNT(*) as count FROM nutrition_database")
        count = cursor.fetchone()['count']
        print(f"数据库中总共有 {count} 条营养数据记录")
        
        # 显示前10条记录
        cursor.execute("""
            SELECT food_name, food_name_en, category, calories, protein, fat, carbohydrates 
            FROM nutrition_database 
            ORDER BY id 
            LIMIT 10
        """)
        
        print("\n前10条记录:")
        print("-" * 80)
        for record in cursor.fetchall():
            print(f"{record['food_name']} ({record['food_name_en']}) - {record['category']}")
            print(f"  热量: {record['calories']}kcal, 蛋白质: {record['protein']}g, 脂肪: {record['fat']}g, 碳水: {record['carbohydrates']}g")
            print()
        
        # 按分类统计
        cursor.execute("""
            SELECT category, COUNT(*) as count 
            FROM nutrition_database 
            GROUP BY category 
            ORDER BY count DESC
        """)
        
        print("按分类统计:")
        print("-" * 30)
        for record in cursor.fetchall():
            print(f"{record['category']}: {record['count']} 种食物")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"验证数据时出错: {e}")

if __name__ == "__main__":
    verify_import()