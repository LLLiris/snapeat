@echo off
echo ========================================
echo 膳知(NutriMind) 服务启动脚本
echo ========================================

echo.
echo 正在启动 PostgreSQL 和 Redis 服务...
docker-compose up -d postgres redis

echo.
echo 等待服务启动完成...
timeout /t 10 /nobreak > nul

echo.
echo 检查服务状态...
docker-compose ps

echo.
echo ========================================
echo 服务信息:
echo ========================================
echo PostgreSQL: localhost:5432
echo   数据库: nutrimind
echo   用户名: nutrimind_user
echo   密码: nutrimind_pass
echo.
echo Redis: localhost:6379
echo   密码: nutrimind_redis_pass
echo.
echo ========================================
echo 可选管理界面 (开发环境):
echo ========================================
echo 启动 PgAdmin: docker-compose --profile dev up -d pgadmin
echo 访问地址: http://localhost:8080
echo   邮箱: admin@nutrimind.com
echo   密码: admin123
echo.
echo 启动 Redis Commander: docker-compose --profile dev up -d redis-commander
echo 访问地址: http://localhost:8081
echo ========================================

pause