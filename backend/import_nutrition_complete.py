#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整的营养数据导入脚本
基于实际的数据库表结构导入CSV数据
"""

import os
import sys
import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 数据库连接配置
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'nutrimind',
    'user': 'nutrimind_user',
    'password': 'nutrimind_pass'
}

def get_db_connection():
    """获取数据库连接"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        logger.error(f"数据库连接失败: {e}")
        return None

def clear_existing_data(conn):
    """清空现有数据"""
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM nutrition_database;")
            cursor.execute("ALTER SEQUENCE nutrition_database_id_seq RESTART WITH 1;")
        conn.commit()
        logger.info("已清空现有营养数据")
    except Exception as e:
        logger.error(f"清空数据失败: {e}")
        conn.rollback()

def import_nutrition_data():
    """导入营养数据"""
    # 获取CSV文件路径
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'nutrition_db.csv')
    
    if not os.path.exists(csv_path):
        logger.error(f"CSV文件不存在: {csv_path}")
        return False
    
    # 连接数据库
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        # 清空现有数据
        clear_existing_data(conn)
        
        # 读取CSV文件
        logger.info(f"正在读取CSV文件: {csv_path}")
        df = pd.read_csv(csv_path, encoding='utf-8')
        logger.info(f"CSV文件包含 {len(df)} 行数据")
        
        # 准备插入语句
        insert_sql = """
        INSERT INTO nutrition_database (food_name, calories, protein, fat, carbohydrates)
        VALUES (%s, %s, %s, %s, %s)
        """
        
        success_count = 0
        error_count = 0
        
        with conn.cursor() as cursor:
            for index, row in df.iterrows():
                try:
                    # 提取基本营养信息
                    food_name = str(row.get('food_name', '')).strip()
                    calories = float(row.get('calories', 0))
                    protein = float(row.get('protein', 0))
                    fat = float(row.get('fat', 0))
                    carbohydrates = float(row.get('carbohydrates', 0))
                    
                    # 跳过空的食物名称
                    if not food_name:
                        logger.warning(f"第 {index + 1} 行: 食物名称为空，跳过")
                        continue
                    
                    # 插入数据
                    cursor.execute(insert_sql, (food_name, calories, protein, fat, carbohydrates))
                    success_count += 1
                    
                    if (index + 1) % 100 == 0:
                        logger.info(f"已处理 {index + 1} 行数据...")
                        
                except Exception as e:
                    error_count += 1
                    logger.error(f"第 {index + 1} 行数据导入失败: {e}")
                    logger.error(f"数据内容: {row.to_dict()}")
                    continue
            
            # 提交事务
            conn.commit()
            logger.info(f"数据导入完成! 成功: {success_count}, 失败: {error_count}")
        
        # 验证导入结果
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM nutrition_database;")
            count = cursor.fetchone()[0]
            logger.info(f"数据库中现有 {count} 条营养数据记录")
        
        return True
        
    except Exception as e:
        logger.error(f"导入过程中发生错误: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def main():
    """主函数"""
    logger.info("开始导入营养数据...")
    
    if import_nutrition_data():
        logger.info("营养数据导入成功!")
        return 0
    else:
        logger.error("营养数据导入失败!")
        return 1

if __name__ == "__main__":
    sys.exit(main())