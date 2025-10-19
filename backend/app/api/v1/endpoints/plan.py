"""
个性化方案生成API
"""
import asyncio
from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.nutrition import AnalysisRecord, PersonalizedPlan
from app.schemas.plan import (
    PlanGenerateRequest, 
    PersonalizedPlanResponse, 
    PlanListResponse,
    ErrorResponse
)
from app.services.ai_agents import PlanOrchestrator, AnalysisContext
from app.services.pdf_service import generate_health_plan_pdf

router = APIRouter()

@router.post("/generate", response_model=PersonalizedPlanResponse)
async def generate_personalized_plan(
    request: PlanGenerateRequest,
    db: Session = Depends(get_db)
):
    """
    生成个性化健康方案
    
    基于用户的分析记录、健康目标和饮食需求，
    调用AI代理生成个性化的健康、膳食和运动方案
    """
    
    try:
        # 1. 验证分析记录是否存在
        analysis_record = db.query(AnalysisRecord).filter(
            AnalysisRecord.id == request.analysis_id
        ).first()
        
        if not analysis_record:
            raise HTTPException(
                status_code=404, 
                detail=f"分析记录 {request.analysis_id} 不存在"
            )
        
        # 2. 构建分析上下文
        context = AnalysisContext()
        context.image_path = analysis_record.image_path
        context.image_caption = analysis_record.ai_description
        context.identified_foods = analysis_record.recognized_foods
        context.health_goal = request.health_goal
        context.dietary_needs = request.dietary_needs
        context.user_preferences = request.user_preferences or {}
        
        # 从营养分析结果中提取总营养信息
        nutrition_analysis = analysis_record.nutrition_analysis
        if isinstance(nutrition_analysis, dict) and "total_nutrition" in nutrition_analysis:
            total_nutrition = nutrition_analysis["total_nutrition"]
            context.total_nutrition = {
                "calories_100g": total_nutrition.get("calories", 0),
                "protein_100g": total_nutrition.get("protein", 0),
                "fat_100g": total_nutrition.get("fat", 0),
                "carbs_100g": total_nutrition.get("carbohydrate", 0)
            }
        
        # 3. 初始化方案编排器并生成方案
        orchestrator = PlanOrchestrator()
        
        try:
            plan_result = await orchestrator.generate_plan(context)
        finally:
            await orchestrator.close()
        
        # 4. 保存方案到数据库
        personalized_plan = PersonalizedPlan(
            session_id=analysis_record.session_id,
            analysis_record_id=request.analysis_id,
            user_goals={
                "health_goal": request.health_goal,
                "dietary_needs": request.dietary_needs
            },
            user_preferences=request.user_preferences,
            diet_plan={
                "recommendations": plan_result["diet_recommendations"],
                "generated_at": plan_result["generated_at"]
            },
            fitness_plan={
                "workout_plan": plan_result["fitness_plan"],
                "generated_at": plan_result["generated_at"]
            },
            health_suggestions={
                "analysis": plan_result["health_analysis"],
                "generated_at": plan_result["generated_at"]
            }
        )
        
        db.add(personalized_plan)
        db.commit()
        db.refresh(personalized_plan)
        
        # 5. 构造响应
        response = PersonalizedPlanResponse(
            plan_id=personalized_plan.id,
            session_id=personalized_plan.session_id,
            analysis_id=request.analysis_id,
            health_goal=request.health_goal,
            dietary_needs=request.dietary_needs,
            health_analysis=plan_result["health_analysis"],
            diet_recommendations=plan_result["diet_recommendations"],
            fitness_plan=plan_result["fitness_plan"],
            created_at=personalized_plan.created_at.isoformat(),
            status=plan_result["status"]
        )
        
        return response
        
    except HTTPException:
        # 重新抛出HTTP异常
        raise
    except Exception as e:
        print(f"生成个性化方案时发生错误: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"生成方案失败: {str(e)}"
        )

@router.post("/generate-stream")
async def generate_personalized_plan_stream(
    request: PlanGenerateRequest,
    db: Session = Depends(get_db)
):
    """
    流式生成个性化健康方案
    
    基于用户的分析记录、健康目标和饮食需求，
    以流式方式调用AI代理生成个性化的健康方案
    """
    
    async def generate_stream():
        try:
            # 1. 验证分析记录是否存在
            analysis_record = db.query(AnalysisRecord).filter(
                AnalysisRecord.id == request.analysis_id
            ).first()
            
            if not analysis_record:
                yield f"data: 错误：分析记录 {request.analysis_id} 不存在\n\n"
                yield "data: [DONE]\n\n"
                return
            
            # 2. 构建分析上下文
            context = AnalysisContext()
            context.image_path = analysis_record.image_path
            context.image_caption = analysis_record.ai_description
            context.identified_foods = analysis_record.recognized_foods
            context.health_goal = request.health_goal
            context.dietary_needs = request.dietary_needs
            context.user_preferences = request.user_preferences or {}
            
            # 从营养分析结果中提取总营养信息
            nutrition_analysis = analysis_record.nutrition_analysis
            if isinstance(nutrition_analysis, dict) and "total_nutrition" in nutrition_analysis:
                total_nutrition = nutrition_analysis["total_nutrition"]
                context.total_nutrition = {
                    "calories_100g": total_nutrition.get("calories", 0),
                    "protein_100g": total_nutrition.get("protein", 0),
                    "fat_100g": total_nutrition.get("fat", 0),
                    "carbs_100g": total_nutrition.get("carbohydrate", 0)
                }
            
            # 3. 初始化方案编排器并流式生成方案
            orchestrator = PlanOrchestrator()
            
            try:
                async for chunk in orchestrator.generate_plan_stream(context):
                    yield chunk
            finally:
                await orchestrator.close()
                
        except Exception as e:
            print(f"流式生成个性化方案时发生错误: {e}")
            yield f"data: 生成方案失败: {str(e)}\n\n"
            yield "data: [DONE]\n\n"
    
    return StreamingResponse(
        generate_stream(),
        media_type="text/event-stream; charset=utf-8",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type",
            "Content-Type": "text/event-stream; charset=utf-8",
            "Transfer-Encoding": "chunked"
        }
    )

@router.get("/list/{session_id}", response_model=PlanListResponse)
async def get_user_plans(
    session_id: str,
    limit: int = 10,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """获取用户的个性化方案列表"""
    try:
        # 查询用户的方案
        plans_query = db.query(PersonalizedPlan).filter(
            PersonalizedPlan.session_id == session_id
        ).order_by(PersonalizedPlan.created_at.desc())
        
        total = plans_query.count()
        plans = plans_query.offset(offset).limit(limit).all()
        
        # 构造响应
        plan_responses = []
        for plan in plans:
            user_goals = plan.user_goals or {}
            diet_plan = plan.diet_plan or {}
            fitness_plan = plan.fitness_plan or {}
            health_suggestions = plan.health_suggestions or {}
            
            plan_response = PersonalizedPlanResponse(
                plan_id=plan.id,
                session_id=plan.session_id,
                analysis_id=plan.analysis_record_id,
                health_goal=user_goals.get("health_goal", ""),
                dietary_needs=user_goals.get("dietary_needs", []),
                health_analysis=health_suggestions.get("analysis", ""),
                diet_recommendations=diet_plan.get("recommendations", []),
                fitness_plan=fitness_plan.get("workout_plan", ""),
                created_at=plan.created_at.isoformat(),
                status="success"
            )
            plan_responses.append(plan_response)
        
        return PlanListResponse(plans=plan_responses, total=total)
        
    except Exception as e:
        print(f"获取方案列表时发生错误: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"获取方案列表失败: {str(e)}"
        )

@router.get("/detail/{plan_id}", response_model=PersonalizedPlanResponse)
async def get_plan_detail(
    plan_id: int,
    db: Session = Depends(get_db)
):
    """获取方案详情"""
    try:
        plan = db.query(PersonalizedPlan).filter(
            PersonalizedPlan.id == plan_id
        ).first()
        
        if not plan:
            raise HTTPException(status_code=404, detail="方案不存在")
        
        user_goals = plan.user_goals or {}
        diet_plan = plan.diet_plan or {}
        fitness_plan = plan.fitness_plan or {}
        health_suggestions = plan.health_suggestions or {}
        
        response = PersonalizedPlanResponse(
            plan_id=plan.id,
            session_id=plan.session_id,
            analysis_id=plan.analysis_record_id,
            health_goal=user_goals.get("health_goal", ""),
            dietary_needs=user_goals.get("dietary_needs", []),
            health_analysis=health_suggestions.get("analysis", ""),
            diet_recommendations=diet_plan.get("recommendations", []),
            fitness_plan=fitness_plan.get("workout_plan", ""),
            created_at=plan.created_at.isoformat(),
            status="success"
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"获取方案详情时发生错误: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"获取方案详情失败: {str(e)}"
        )

@router.delete("/{plan_id}")
async def delete_plan(
    plan_id: int,
    db: Session = Depends(get_db)
):
    """删除方案"""
    try:
        plan = db.query(PersonalizedPlan).filter(
            PersonalizedPlan.id == plan_id
        ).first()
        
        if not plan:
            raise HTTPException(status_code=404, detail="方案不存在")
        
        db.delete(plan)
        db.commit()
        
        return {"message": f"方案 {plan_id} 已删除"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"删除方案时发生错误: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"删除方案失败: {str(e)}"
        )

@router.get("/{plan_id}/pdf")
async def download_plan_pdf(
    plan_id: int,
    db: Session = Depends(get_db)
):
    """
    下载方案PDF报告
    
    根据方案ID生成并下载PDF格式的健康报告
    """
    try:
        # 获取方案数据
        plan = db.query(PersonalizedPlan).filter(
            PersonalizedPlan.id == plan_id
        ).first()
        
        if not plan:
            raise HTTPException(status_code=404, detail="方案不存在")
        
        # 获取关联的分析记录
        analysis_record = db.query(AnalysisRecord).filter(
            AnalysisRecord.id == plan.analysis_record_id
        ).first()
        
        # 准备PDF数据
        user_goals = plan.user_goals or {}
        diet_plan = plan.diet_plan or {}
        fitness_plan = plan.fitness_plan or {}
        health_suggestions = plan.health_suggestions or {}
        
        plan_data = {
            'plan_id': plan.id,
            'created_at': plan.created_at.strftime('%Y年%m月%d日 %H:%M'),
            'health_goal': user_goals.get("health_goal", "保持健康"),
            'dietary_needs': user_goals.get("dietary_needs", []),
            'health_analysis': health_suggestions.get("analysis", ""),
            'diet_recommendations': diet_plan.get("recommendations", []),
            'fitness_plan': fitness_plan.get("workout_plan", "")
        }
        
        # 准备营养分析数据（如果有）
        analysis_data = None
        if analysis_record and analysis_record.nutrition_analysis:
            nutrition_analysis = analysis_record.nutrition_analysis
            if isinstance(nutrition_analysis, dict):
                analysis_data = {
                    'total_nutrition': nutrition_analysis.get("total_nutrition", {}),
                    'identified_foods': analysis_record.recognized_foods or []
                }
        
        # 生成PDF
        pdf_bytes = generate_health_plan_pdf(plan_data, analysis_data)
        
        # 生成文件名
        from urllib.parse import quote
        filename = f"健康方案报告_{plan.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        encoded_filename = quote(filename.encode('utf-8'))
        
        # 返回PDF文件
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}",
                "Content-Type": "application/pdf; charset=utf-8"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"生成PDF时发生错误: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"生成PDF失败: {str(e)}"
        )