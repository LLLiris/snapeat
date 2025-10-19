#!/usr/bin/env python3
"""
营养数据导入脚本
将CSV文件中的营养数据导入到数据库中
"""
import os
import sys
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.config import settings
from app.core.database import Base
from app.models.nutrition import NutritionDatabase

def import_nutrition_data():
    """导入营养数据"""
    # 创建数据库连接
    engine = create_engine(settings.DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # 创建表
    Base.metadata.create_all(bind=engine)
    
    # 读取CSV文件
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "nutrition_db.csv")
    
    if not os.path.exists(csv_path):
        print(f"CSV文件不存在: {csv_path}")
        return
    
    print(f"正在读取CSV文件: {csv_path}")
    df = pd.read_csv(csv_path)
    
    # 创建数据库会话
    db = SessionLocal()
    
    try:
        # 清空现有数据
        db.query(NutritionDatabase).delete()
        db.commit()
        print("已清空现有营养数据")
        
        # 导入新数据
        imported_count = 0
        for index, row in df.iterrows():
            try:
                nutrition = NutritionDatabase(
                    food_name=row['food_name'],
                    food_name_en=row['food_name_en'],
                    category=row['category'],
                    calories=float(row['calories']),
                    protein=float(row['protein']),
                    fat=float(row['fat']),
                    carbohydrates=float(row['carbohydrate']),
                    fiber=float(row['fiber']) if pd.notna(row['fiber']) else None,
                    sugar=float(row['sugar']) if pd.notna(row['sugar']) else None,
                    vitamin_a=float(row['vitamin_a']) if pd.notna(row['vitamin_a']) else None,
                    vitamin_c=float(row['vitamin_c']) if pd.notna(row['vitamin_c']) else None,
                    calcium=float(row['calcium']) if pd.notna(row['calcium']) else None,
                    iron=float(row['iron']) if pd.notna(row['iron']) else None,
                    description=row['description'] if pd.notna(row['description']) else None,
                    aliases=row['aliases'] if pd.notna(row['aliases']) else None
                )
                
                db.add(nutrition)
                imported_count += 1
                
                if imported_count % 10 == 0:
                    print(f"已导入 {imported_count} 条记录...")
                    
            except Exception as e:
                print(f"导入第 {index+1} 行数据时出错: {e}")
                print(f"数据内容: {row.to_dict()}")
                continue
        
        # 提交事务
        try:
            db.commit()
            print(f"成功导入 {imported_count} 条营养数据记录")
        except Exception as e:
            print(f"提交事务时出错: {e}")
            db.rollback()
            raise
        
        # 验证导入结果
        total_count = db.query(NutritionDatabase).count()
        print(f"数据库中总共有 {total_count} 条营养数据记录")
        
        # 显示一些示例数据
        print("\n示例数据:")
        sample_foods = db.query(NutritionDatabase).limit(5).all()
        for food in sample_foods:
            print(f"- {food.food_name} ({food.food_name_en}): {food.calories}kcal, 蛋白质{food.protein}g")
            
    except Exception as e:
        print(f"导入数据时发生错误: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("开始导入营养数据...")
    import_nutrition_data()
    print("导入完成!")