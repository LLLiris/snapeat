"""
健康检查相关API
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db, test_db_connection, test_redis_connection

router = APIRouter()

@router.get("/check")
async def health_check():
    """基础健康检查"""
    return {"status": "healthy", "service": "nutrimind-api"}

@router.get("/db")
async def database_health(db: Session = Depends(get_db)):
    """数据库连接检查"""
    try:
        # 测试数据库查询
        db.execute("SELECT 1")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}

@router.get("/redis")
async def redis_health():
    """Redis连接检查"""
    try:
        if test_redis_connection():
            return {"status": "healthy", "redis": "connected"}
        else:
            return {"status": "unhealthy", "redis": "disconnected"}
    except Exception as e:
        return {"status": "unhealthy", "redis": "disconnected", "error": str(e)}

@router.get("/full")
async def full_health_check(db: Session = Depends(get_db)):
    """完整健康检查"""
    result = {
        "service": "nutrimind-api",
        "status": "healthy",
        "checks": {}
    }
    
    # 检查数据库
    try:
        db.execute("SELECT 1")
        result["checks"]["database"] = {"status": "healthy", "message": "connected"}
    except Exception as e:
        result["checks"]["database"] = {"status": "unhealthy", "message": str(e)}
        result["status"] = "unhealthy"
    
    # 检查Redis
    try:
        if test_redis_connection():
            result["checks"]["redis"] = {"status": "healthy", "message": "connected"}
        else:
            result["checks"]["redis"] = {"status": "unhealthy", "message": "disconnected"}
            result["status"] = "unhealthy"
    except Exception as e:
        result["checks"]["redis"] = {"status": "unhealthy", "message": str(e)}
        result["status"] = "unhealthy"
    
    return result