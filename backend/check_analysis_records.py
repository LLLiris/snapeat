#!/usr/bin/env python3
"""
检查分析记录数据
"""
from app.core.database import engine, SessionLocal
from app.models.nutrition import AnalysisRecord
import sqlalchemy as sa

def check_analysis_records():
    try:
        # 创建数据库会话
        db = SessionLocal()
        
        print('=== 检查分析记录表 ===')
        
        # 检查表是否存在
        inspector = sa.inspect(engine)
        tables = inspector.get_table_names()
        print(f'现有表: {tables}')
        
        if 'analysis_records' not in tables:
            print('analysis_records表不存在！')
            return
            
        # 查询所有分析记录
        records = db.query(AnalysisRecord).all()
        print(f'\n总记录数: {len(records)}')
        
        if len(records) == 0:
            print('数据库中没有分析记录！')
            return
            
        # 显示最近的5条记录
        recent_records = db.query(AnalysisRecord).order_by(AnalysisRecord.created_at.desc()).limit(5).all()
        
        print('\n=== 最近5条记录 ===')
        for i, record in enumerate(recent_records, 1):
            print(f'\n记录 {i}:')
            print(f'  ID: {record.id}')
            print(f'  Session ID: {record.session_id}')
            print(f'  图片文件名: {record.image_filename}')
            print(f'  AI描述: {record.ai_description[:100] if record.ai_description else "无"}...')
            print(f'  识别食物: {record.recognized_foods}')
            print(f'  总热量: {record.total_calories}')
            print(f'  创建时间: {record.created_at}')
            
        # 按session_id分组统计
        print('\n=== 按Session ID分组统计 ===')
        session_counts = db.query(
            AnalysisRecord.session_id, 
            sa.func.count(AnalysisRecord.id).label('count')
        ).group_by(AnalysisRecord.session_id).all()
        
        for session_id, count in session_counts:
            print(f'  Session {session_id}: {count} 条记录')
            
        db.close()
        
    except Exception as e:
        print(f'检查失败: {e}')
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_analysis_records()