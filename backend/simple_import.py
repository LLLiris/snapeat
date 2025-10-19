#!/usr/bin/env python3
"""
简化的营养数据导入脚本
"""
import os
import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor

def import_nutrition_data():
    """导入营养数据"""
    # 数据库连接参数
    conn_params = {
        'host': 'localhost',
        'port': 5432,
        'database': 'nutrimind',
        'user': 'nutrimind_user',
        'password': 'nutrimind_pass'
    }
    
    # 读取CSV文件
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "nutrition_db.csv")
    
    if not os.path.exists(csv_path):
        print(f"CSV文件不存在: {csv_path}")
        return
    
    print(f"正在读取CSV文件: {csv_path}")
    df = pd.read_csv(csv_path, encoding='utf-8')
    print(f"读取到 {len(df)} 条记录")
    
    try:
        # 连接数据库
        conn = psycopg2.connect(**conn_params)
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # 清空现有数据
        cursor.execute("DELETE FROM nutrition_database")
        print("已清空现有营养数据")
        
        # 准备插入语句
        insert_sql = """
        INSERT INTO nutrition_database (
            food_name, food_name_en, category, calories, protein, fat, carbohydrates,
            fiber, sugar, vitamin_a, vitamin_c, calcium, iron, description, aliases
        ) VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
        )
        """
        
        # 导入数据
        imported_count = 0
        for index, row in df.iterrows():
            try:
                values = (
                    row['food_name'],
                    row['food_name_en'],
                    row['category'],
                    float(row['calories']),
                    float(row['protein']),
                    float(row['fat']),
                    float(row['carbohydrate']),
                    float(row['fiber']) if pd.notna(row['fiber']) else None,
                    float(row['sugar']) if pd.notna(row['sugar']) else None,
                    float(row['vitamin_a']) if pd.notna(row['vitamin_a']) else None,
                    float(row['vitamin_c']) if pd.notna(row['vitamin_c']) else None,
                    float(row['calcium']) if pd.notna(row['calcium']) else None,
                    float(row['iron']) if pd.notna(row['iron']) else None,
                    row['description'] if pd.notna(row['description']) else None,
                    row['aliases'] if pd.notna(row['aliases']) else None
                )
                
                cursor.execute(insert_sql, values)
                imported_count += 1
                
                if imported_count % 10 == 0:
                    print(f"已导入 {imported_count} 条记录...")
                    
            except Exception as e:
                print(f"导入第 {index+1} 行数据时出错: {e}")
                print(f"数据内容: {row.to_dict()}")
                continue
        
        # 提交事务
        conn.commit()
        print(f"成功导入 {imported_count} 条营养数据记录")
        
        # 验证导入结果
        cursor.execute("SELECT COUNT(*) FROM nutrition_database")
        total_count = cursor.fetchone()[0]
        print(f"数据库中总共有 {total_count} 条营养数据记录")
        
        # 显示前几条记录
        cursor.execute("SELECT food_name, food_name_en, category, calories FROM nutrition_database LIMIT 5")
        records = cursor.fetchall()
        print("\n前5条记录:")
        for record in records:
            print(f"  {record['food_name']} ({record['food_name_en']}) - {record['category']} - {record['calories']}kcal")
        
    except Exception as e:
        print(f"数据库操作出错: {e}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    print("开始导入营养数据...")
    import_nutrition_data()
    print("导入完成!")