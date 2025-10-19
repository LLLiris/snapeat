#!/usr/bin/env python3
"""
检查数据库表结构
"""
from app.core.database import engine
from app.models.nutrition import Base
import sqlalchemy as sa

def check_database():
    try:
        with engine.connect() as conn:
            print('数据库连接成功')
            
            # 检查表是否存在
            inspector = sa.inspect(engine)
            tables = inspector.get_table_names()
            print(f'现有表: {tables}')
            
            # 检查personalized_plans表结构
            if 'personalized_plans' in tables:
                columns = inspector.get_columns('personalized_plans')
                print('personalized_plans表字段:')
                for col in columns:
                    print(f'  - {col["name"]}: {str(col["type"])}')
            else:
                print('personalized_plans表不存在，正在创建...')
                Base.metadata.create_all(bind=engine)
                print('表创建完成')
                
    except Exception as e:
        print(f'数据库错误: {e}')

if __name__ == "__main__":
    check_database()