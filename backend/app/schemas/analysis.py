"""
分析相关的Pydantic模型
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class NutritionInfo(BaseModel):
    """营养信息模型"""
    id: Optional[int] = None
    food_name: str
    category: Optional[str] = None
    calories: float = Field(..., description="热量(kcal/100g)")
    protein: float = Field(..., description="蛋白质(g/100g)")
    fat: float = Field(..., description="脂肪(g/100g)")
    carbohydrate: float = Field(..., description="碳水化合物(g/100g)")
    fiber: Optional[float] = Field(None, description="膳食纤维(g/100g)")
    sugar: Optional[float] = Field(None, description="糖分(g/100g)")
    vitamin_a: Optional[float] = Field(None, description="维生素A(μg/100g)")
    vitamin_c: Optional[float] = Field(None, description="维生素C(mg/100g)")
    calcium: Optional[float] = Field(None, description="钙(mg/100g)")
    iron: Optional[float] = Field(None, description="铁(mg/100g)")
    match_score: Optional[int] = Field(None, description="匹配度分数(0-100)")
    matched_name: Optional[str] = Field(None, description="匹配到的食物名称")
    status: str = Field(..., description="查询状态: found/not_found")

class TotalNutrition(BaseModel):
    """总营养成分模型"""
    calories: float = Field(..., description="总热量(kcal)")
    protein: float = Field(..., description="总蛋白质(g)")
    fat: float = Field(..., description="总脂肪(g)")
    carbohydrate: float = Field(..., description="总碳水化合物(g)")
    fiber: float = Field(..., description="总膳食纤维(g)")

class AnalysisResponse(BaseModel):
    """分析结果响应模型"""
    session_id: str = Field(..., description="会话ID")
    analysis_id: int = Field(..., description="分析记录ID")
    
    # AI识别结果
    ai_description: str = Field(..., description="AI图像描述")
    recognized_foods: List[str] = Field(..., description="识别的食物名称列表")
    
    # 营养分析结果
    nutrition_analysis: List[NutritionInfo] = Field(..., description="详细营养分析")
    total_nutrition: TotalNutrition = Field(..., description="总营养成分")
    food_count: int = Field(..., description="识别的食物数量")
    
    # 元数据
    image_filename: str = Field(..., description="图片文件名")
    created_at: str = Field(..., description="创建时间")

class AnalysisRequest(BaseModel):
    """分析请求模型"""
    user_text: Optional[str] = Field(None, description="用户输入的食物描述")
    session_id: Optional[str] = Field(None, description="会话ID，如果不提供将自动生成")

class ErrorResponse(BaseModel):
    """错误响应模型"""
    error: str = Field(..., description="错误类型")
    message: str = Field(..., description="错误信息")
    details: Optional[Dict[str, Any]] = Field(None, description="错误详情")