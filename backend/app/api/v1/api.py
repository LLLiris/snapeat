"""
API v1 路由汇总
"""
from fastapi import APIRouter
from app.api.v1.endpoints import analysis, health, plan

api_router = APIRouter()

# 注册各个模块的路由
api_router.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(plan.router, prefix="/plan", tags=["plan"])