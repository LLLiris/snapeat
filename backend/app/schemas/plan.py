"""
个性化方案相关的Pydantic模型
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class PlanGenerateRequest(BaseModel):
    """生成方案请求模型"""
    analysis_id: int = Field(..., description="分析记录ID")
    health_goal: str = Field(..., description="健康目标", example="减脂")
    dietary_needs: List[str] = Field(default=[], description="特殊饮食需求", example=["低盐", "无糖"])
    user_preferences: Optional[Dict[str, Any]] = Field(default={}, description="用户偏好设置")

class HealthAnalysis(BaseModel):
    """健康分析结果"""
    content: str = Field(..., description="健康分析内容")
    recommendations: List[str] = Field(default=[], description="具体建议")

class DietPlan(BaseModel):
    """膳食计划"""
    daily_meals: List[str] = Field(..., description="每日膳食建议")
    nutrition_tips: List[str] = Field(default=[], description="营养贴士")

class FitnessPlan(BaseModel):
    """健身计划"""
    workout_schedule: str = Field(..., description="运动安排")
    exercise_tips: List[str] = Field(default=[], description="运动贴士")

class PersonalizedPlanResponse(BaseModel):
    """个性化方案响应模型"""
    plan_id: int = Field(..., description="方案ID")
    session_id: str = Field(..., description="会话ID")
    analysis_id: int = Field(..., description="关联的分析记录ID")
    
    # 用户输入信息
    health_goal: str = Field(..., description="健康目标")
    dietary_needs: List[str] = Field(..., description="特殊饮食需求")
    
    # AI生成的方案
    health_analysis: str = Field(..., description="健康分析报告")
    diet_recommendations: List[str] = Field(..., description="膳食建议")
    fitness_plan: str = Field(..., description="健身计划")
    
    # 元数据
    created_at: str = Field(..., description="创建时间")
    status: str = Field(..., description="生成状态")

class PlanListResponse(BaseModel):
    """方案列表响应"""
    plans: List[PersonalizedPlanResponse] = Field(..., description="方案列表")
    total: int = Field(..., description="总数量")

class ErrorResponse(BaseModel):
    """错误响应模型"""
    error: str = Field(..., description="错误类型")
    message: str = Field(..., description="错误信息")
    details: Optional[Dict[str, Any]] = Field(None, description="错误详情")