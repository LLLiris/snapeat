-- 膳知(NutriMind) 数据库初始化脚本
-- 创建时间: 2025年

-- 设置数据库编码
SET client_encoding = 'UTF8';

-- 创建扩展 (如果需要)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 营养数据库表
CREATE TABLE IF NOT EXISTS nutrition_database (
    id SERIAL PRIMARY KEY,
    food_name VARCHAR(255) NOT NULL UNIQUE,
    calories FLOAT NOT NULL DEFAULT 0,
    protein FLOAT NOT NULL DEFAULT 0,
    fat FLOAT NOT NULL DEFAULT 0,
    carbohydrates FLOAT NOT NULL DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 分析记录表
CREATE TABLE IF NOT EXISTS analysis_records (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    image_path VARCHAR(500),
    recognized_foods JSONB,
    nutrition_analysis JSONB,
    health_suggestions JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 个性化方案表
CREATE TABLE IF NOT EXISTS personalized_plans (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    health_goals TEXT[],
    dietary_preferences JSONB,
    recommended_foods JSONB,
    nutrition_targets JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_analysis_records_session_id ON analysis_records(session_id);
CREATE INDEX IF NOT EXISTS idx_analysis_records_created_at ON analysis_records(created_at);
CREATE INDEX IF NOT EXISTS idx_personalized_plans_session_id ON personalized_plans(session_id);
CREATE INDEX IF NOT EXISTS idx_nutrition_database_food_name ON nutrition_database(food_name);

-- 插入基础营养数据 (示例数据)
INSERT INTO nutrition_database (food_name, calories, protein, fat, carbohydrates) VALUES
('苹果', 52, 0.3, 0.2, 14),
('香蕉', 89, 1.1, 0.3, 23),
('米饭', 130, 2.7, 0.3, 28),
('鸡胸肉', 165, 31, 3.6, 0),
('西兰花', 34, 2.8, 0.4, 7),
('鸡蛋', 155, 13, 11, 1.1),
('牛奶', 42, 3.4, 1, 5),
('面包', 265, 9, 3.2, 49),
('胡萝卜', 41, 0.9, 0.2, 10),
('菠菜', 23, 2.9, 0.4, 3.6)
ON CONFLICT (food_name) DO NOTHING;

-- 创建更新时间触发器函数
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 为需要的表创建更新时间触发器
CREATE TRIGGER update_nutrition_database_updated_at 
    BEFORE UPDATE ON nutrition_database 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_personalized_plans_updated_at 
    BEFORE UPDATE ON personalized_plans 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- 创建清理过期会话数据的函数 (可选)
CREATE OR REPLACE FUNCTION cleanup_expired_sessions()
RETURNS void AS $$
BEGIN
    -- 删除24小时前的分析记录
    DELETE FROM analysis_records 
    WHERE created_at < CURRENT_TIMESTAMP - INTERVAL '24 hours';
    
    -- 删除24小时前的个性化方案
    DELETE FROM personalized_plans 
    WHERE created_at < CURRENT_TIMESTAMP - INTERVAL '24 hours';
END;
$$ LANGUAGE plpgsql;

-- 输出初始化完成信息
DO $$
BEGIN
    RAISE NOTICE '膳知(NutriMind) 数据库初始化完成！';
    RAISE NOTICE '数据库名称: nutrimind';
    RAISE NOTICE '用户名: nutrimind_user';
    RAISE NOTICE '已创建表: nutrition_database, analysis_records, personalized_plans';
    RAISE NOTICE '已插入基础营养数据: % 条记录', (SELECT COUNT(*) FROM nutrition_database);
END $$;