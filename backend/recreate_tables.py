#!/usr/bin/env python3
"""
重新创建数据库表
"""
from app.core.database import engine
from app.models.nutrition import Base, PersonalizedPlan
import sqlalchemy as sa

def recreate_personalized_plans_table():
    try:
        with engine.connect() as conn:
            print('数据库连接成功')
            
            # 删除旧的personalized_plans表
            print('删除旧的personalized_plans表...')
            conn.execute(sa.text('DROP TABLE IF EXISTS personalized_plans CASCADE'))
            conn.commit()
            print('旧表已删除')
            
            # 重新创建表
            print('创建新的personalized_plans表...')
            PersonalizedPlan.__table__.create(bind=engine)
            print('新表创建完成')
            
            # 检查新表结构
            inspector = sa.inspect(engine)
            columns = inspector.get_columns('personalized_plans')
            print('新的personalized_plans表字段:')
            for col in columns:
                print(f'  - {col["name"]}: {str(col["type"])}')
                
    except Exception as e:
        print(f'数据库错误: {e}')

if __name__ == "__main__":
    recreate_personalized_plans_table()