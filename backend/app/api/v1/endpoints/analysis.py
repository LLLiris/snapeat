"""
图像分析相关API
"""
import os
import uuid
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db, get_redis
from app.core.config import settings
from app.models.nutrition import AnalysisRecord
from app.services.ai_service import VisionService, NutritionService
from app.schemas.analysis import AnalysisResponse, ErrorResponse

router = APIRouter()

# 全局AI服务实例
vision_service = VisionService()

@router.post("/upload", response_model=AnalysisResponse)
async def upload_and_analyze(
    image: UploadFile = File(..., description="要分析的食物图片"),
    user_text: Optional[str] = Form(None, description="用户输入的食物描述"),
    session_id: Optional[str] = Form(None, description="会话ID"),
    db: Session = Depends(get_db)
):
    """
    上传图片并进行营养分析
    
    这是核心API，整合了：
    1. 图片上传和存储
    2. BLIP模型图像识别
    3. 营养数据库查询
    4. 结果存储和返回
    """
    
    # 验证文件类型
    if not image.content_type or not image.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="文件必须是图片格式")
    
    # 验证文件大小
    if image.size and image.size > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail=f"文件大小不能超过 {settings.MAX_FILE_SIZE // 1024 // 1024}MB")
    
    # 生成会话ID（如果没有提供）
    if not session_id:
        session_id = str(uuid.uuid4())
    
    try:
        # 1. 保存上传的图片
        file_extension = image.filename.split('.')[-1].lower() if image.filename else 'jpg'
        if file_extension not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail=f"不支持的文件格式，支持: {', '.join(settings.ALLOWED_EXTENSIONS)}")
        
        filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        
        # 确保上传目录存在
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        
        # 保存文件
        with open(file_path, "wb") as buffer:
            content = await image.read()
            buffer.write(content)
        
        print(f"图片已保存: {file_path}")
        
        # 2. 使用AI模型识别食物
        recognized_foods = vision_service.identify_food(file_path, user_text or "")
        ai_description = f"识别到的食物: {', '.join(recognized_foods)}"
        
        print(f"AI识别结果: {recognized_foods}")
        
        # 3. 查询营养数据库
        nutrition_service = NutritionService(db)
        nutrition_analysis = nutrition_service.analyze_nutrition(recognized_foods)
        
        print(f"营养分析完成: {nutrition_analysis['food_count']} 种食物")
        
        # 4. 保存分析记录到数据库
        analysis_record = AnalysisRecord(
            session_id=session_id,
            image_filename=filename,
            image_path=file_path,
            ai_description=ai_description,
            recognized_foods=recognized_foods,
            nutrition_analysis=nutrition_analysis,
            total_calories=nutrition_analysis["total_nutrition"]["calories"]
        )
        
        db.add(analysis_record)
        db.commit()
        db.refresh(analysis_record)
        
        print(f"分析记录已保存: ID={analysis_record.id}")
        
        # 5. 将结果存储到Redis（24小时过期）
        redis_client = get_redis()
        redis_key = f"analysis:{session_id}:{analysis_record.id}"
        redis_client.setex(
            redis_key,
            settings.SESSION_EXPIRE_HOURS * 3600,
            str(analysis_record.id)
        )
        
        # 6. 构造响应
        response = AnalysisResponse(
            session_id=session_id,
            analysis_id=analysis_record.id,
            ai_description=ai_description,
            recognized_foods=recognized_foods,
            nutrition_analysis=nutrition_analysis["recognized_foods"],
            total_nutrition=nutrition_analysis["total_nutrition"],
            food_count=nutrition_analysis["food_count"],
            image_filename=filename,
            created_at=analysis_record.created_at.isoformat()
        )
        
        return response
        
    except HTTPException:
        # 重新抛出HTTP异常
        raise
    except Exception as e:
        print(f"分析过程中发生错误: {e}")
        # 清理可能已保存的文件
        if 'file_path' in locals() and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass
        
        raise HTTPException(
            status_code=500,
            detail=f"分析失败: {str(e)}"
        )

@router.get("/history/{session_id}")
async def get_analysis_history(
    session_id: str,
    db: Session = Depends(get_db)
):
    """获取指定会话的分析历史"""
    try:
        records = db.query(AnalysisRecord).filter(
            AnalysisRecord.session_id == session_id
        ).order_by(AnalysisRecord.created_at.desc()).all()
        
        result_records = []
        for record in records:
            # 从nutrition_analysis中提取总营养信息
            total_nutrition = {"calories": 0, "protein": 0, "fat": 0, "carbs": 0}
            
            if record.nutrition_analysis and isinstance(record.nutrition_analysis, dict):
                # 检查是否有total_nutrition字段
                if "total_nutrition" in record.nutrition_analysis:
                    total_nutrition.update(record.nutrition_analysis["total_nutrition"])
                # 如果没有，则从recognized_foods中累计
                elif "recognized_foods" in record.nutrition_analysis:
                    for food_data in record.nutrition_analysis["recognized_foods"]:
                        if isinstance(food_data, dict) and "nutrition" in food_data:
                            nutrition = food_data["nutrition"]
                            total_nutrition["calories"] += nutrition.get("calories", 0)
                            total_nutrition["protein"] += nutrition.get("protein", 0)
                            total_nutrition["fat"] += nutrition.get("fat", 0)
                            total_nutrition["carbs"] += nutrition.get("carbohydrates", 0)
            
            result_records.append({
                "id": record.id,
                "image_filename": record.image_filename,
                "ai_description": record.ai_description,
                "recognized_foods": record.recognized_foods,
                "total_calories": total_nutrition["calories"],
                "total_protein": total_nutrition["protein"],
                "total_fat": total_nutrition["fat"],
                "total_carbs": total_nutrition["carbs"],
                "created_at": record.created_at.isoformat()
            })
        
        return {
            "session_id": session_id,
            "total_count": len(result_records),
            "records": result_records
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取历史记录失败: {str(e)}")

@router.get("/detail/{analysis_id}")
async def get_analysis_detail(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """获取分析详情"""
    try:
        record = db.query(AnalysisRecord).filter(
            AnalysisRecord.id == analysis_id
        ).first()
        
        if not record:
            raise HTTPException(status_code=404, detail="分析记录不存在")
        
        return {
            "id": record.id,
            "session_id": record.session_id,
            "image_filename": record.image_filename,
            "ai_description": record.ai_description,
            "recognized_foods": record.recognized_foods,
            "nutrition_analysis": record.nutrition_analysis,
            "total_calories": record.total_calories,
            "created_at": record.created_at.isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取详情失败: {str(e)}")

@router.delete("/clear/{session_id}")
async def clear_session_data(
    session_id: str,
    db: Session = Depends(get_db)
):
    """清除指定会话的所有数据"""
    try:
        # 删除数据库记录
        deleted_count = db.query(AnalysisRecord).filter(
            AnalysisRecord.session_id == session_id
        ).delete()
        
        db.commit()
        
        # 清除Redis缓存
        redis_client = get_redis()
        keys = redis_client.keys(f"analysis:{session_id}:*")
        if keys:
            redis_client.delete(*keys)
        
        return {
            "message": f"已清除会话 {session_id} 的所有数据",
            "deleted_records": deleted_count
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"清除数据失败: {str(e)}")