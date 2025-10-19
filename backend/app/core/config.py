"""
应用配置管理
"""
from typing import List, Optional
try:
    from pydantic_settings import BaseSettings
    from pydantic import validator
except ImportError:
    from pydantic import BaseSettings, validator
import os
from pathlib import Path

class Settings(BaseSettings):
    # 项目基本信息
    PROJECT_NAME: str = "NutriMind API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # 应用配置
    APP_NAME: str = "NutriMind"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    
    # 数据库配置
    DATABASE_URL: Optional[str] = None
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "nutrimind"
    DB_USER: str = "nutrimind_user"
    DB_PASSWORD: str = "nutrimind_pass"
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "nutrimind_user"
    POSTGRES_PASSWORD: str = "nutrimind_pass"
    POSTGRES_DB: str = "nutrimind"
    POSTGRES_PORT: int = 5432
    
    # Redis 配置
    REDIS_URL: Optional[str] = None
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str = "nutrimind_redis_pass"
    REDIS_DB: int = 0
    
    # API 配置
    API_V1_PREFIX: str = "/api/v1"
    CORS_ORIGINS: Optional[str] = None
    
    # 会话配置
    SESSION_EXPIRE_HOURS: int = 24
    SESSION_CLEANUP_INTERVAL_HOURS: int = 1
    
    # 文件上传配置
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: List[str] = ["jpg", "jpeg", "png", "webp"]
    
    # AI 模型配置
    BLIP_MODEL_PATH: str = "../models/blip-image-captioning-base"
    VOLCENGINE_API_KEY: Optional[str] = None
    VOLCENGINE_API_SECRET: Optional[str] = None
    VOLCENGINE_BASE_URL: Optional[str] = None
    VOLCENGINE_MODEL: Optional[str] = None
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/app.log"
    
    # CORS 配置
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8080",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://127.0.0.1:8080",
    ]
    
    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v):
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    @property
    def REDIS_URL(self) -> str:
        return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    class Config:
        env_file = "../.env"  # 指向项目根目录的.env文件
        case_sensitive = True

# 创建全局设置实例
settings = Settings()

# 确保上传目录存在
upload_path = Path(settings.UPLOAD_DIR)
upload_path.mkdir(exist_ok=True)