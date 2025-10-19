# 膳知（NutriMind）智能营养分析系统 - 前后端分离需求文档

## 项目概述

### 1.1 项目背景
膳知（NutriMind）是一款基于多模态AI技术的智能营养分析系统，通过图像识别、自然语言处理和营养数据分析，为用户提供专业的营养分析、个性化饮食建议和智能菜谱推荐。

### 1.2 当前系统分析
**现有架构：** Streamlit单体应用
- 前端：Streamlit Web界面
- 后端：Python业务逻辑直接集成
- AI模型：本地BLIP图像识别模型
- 数据：CSV营养数据库
- 外部API：火山引擎大模型API、Google翻译API

**存在问题：**
- 前后端耦合严重，难以独立开发和部署
- 无法支持移动端和多平台访问
- 扩展性和维护性较差
- 无法实现前端技术栈的灵活选择

### 1.3 改造目标
将现有单体应用重构为前后端分离架构，提升系统的可扩展性、维护性和用户体验。

## 系统功能需求

### 2.1 核心功能模块

#### 2.1.1 图像识别与营养分析模块
- **功能描述：** 用户上传食物图片，系统自动识别食物类型并分析营养成分
- **技术实现：** BLIP图像识别模型 + 营养数据库匹配
- **输入：** 图片文件、可选文字描述
- **输出：** 识别的食物列表、营养成分数据（热量、蛋白质、脂肪、碳水化合物）

#### 2.1.2 个性化健康方案生成模块
- **功能描述：** 基于用户健康目标和饮食需求，生成个性化营养分析和建议
- **技术实现：** 多智能体系统 + 大模型API
- **输入：** 健康目标、饮食需求、营养数据
- **输出：** 针对性营养分析、个性化食谱推荐、配套运动方案

##### 2.1.3 会话管理模块
- **功能描述：** 匿名会话管理，临时保存用户分析数据
- **技术实现：** 会话ID + Redis缓存存储
- **输入：** 会话标识、临时数据
- **输出：** 会话状态、临时数据检索

#### 2.1.4 历史记录管理模块
- **功能描述：** 基于会话的临时历史记录（24小时内有效）
- **技术实现：** Redis缓存 + 定时清理
- **输入：** 会话ID、分析结果、时间戳
- **输出：** 当前会话的历史记录列表

### 2.2 系统非功能需求

#### 2.2.1 性能需求
- 图像识别响应时间：< 5秒
- API响应时间：< 2秒
- 并发用户支持：100+
- 系统可用性：99.5%

#### 2.2.2 安全需求
- 会话数据临时存储（24小时自动清理）
- API接口频率限制
- 图片上传安全检查和格式验证
- 敏感信息脱敏处理

#### 2.2.3 兼容性需求
- 支持主流浏览器（Chrome、Firefox、Safari、Edge）
- 支持多种图片格式（JPG、PNG、JPEG）

## 技术架构设计

### 3.1 整体架构

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   前端应用      │    │   后端API服务   │    │   AI模型服务    │
│   (Vue.js)      │◄──►│   (FastAPI)     │◄──►│   (Python)      │
│                 │    │                 │    │                 │
│ - 匿名会话界面  │    │ - RESTful API   │    │ - BLIP模型      │
│ - 状态管理      │    │ - 会话管理      │    │ - 图像处理      │
│ - 路由管理      │    │ - 数据验证      │    │ - 营养分析      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   数据存储层    │
                       │                 │
                       │ - PostgreSQL DB │
                       │ - Redis会话缓存 │
                       │ - 临时文件存储  │
                       └─────────────────┘
```

### 3.2 前端技术栈

#### 3.2.1 核心框架
- **Vue.js 3** - 主框架
- **Vue Router** - 路由管理
- **Pinia** - 状态管理
- **TypeScript** - 类型安全

#### 3.2.2 UI组件库
- **Element Plus** - UI组件库
- **Tailwind CSS** - 样式框架

#### 3.2.3 工具链
- **Vite** - 构建工具
- **Axios** - HTTP客户端
- **Chart.js** - 图表组件

### 3.3 后端技术栈

#### 3.3.1 核心框架
- **FastAPI** - Web框架
- **Python 3.9+** - 编程语言
- **Pydantic** - 数据验证

#### 3.3.2 数据库
- **PostgreSQL** - 主数据库（营养数据）
- **Redis** - 会话缓存数据库
- **SQLAlchemy** - ORM框架

#### 3.3.3 AI/ML组件
- **Transformers** - BLIP模型
- **PyTorch** - 深度学习框架
- **Pillow** - 图像处理
- **pandas** - 数据处理

## API接口设计

### 4.1 会话管理接口

```
POST /api/v1/session/create    # 创建新会话
GET  /api/v1/session/{id}      # 获取会话信息
PUT  /api/v1/session/{id}      # 更新会话临时配置
```

### 4.2 营养分析接口

```
POST /api/v1/analysis/upload   # 上传图片并分析（需要session_id）
GET  /api/v1/analysis/history/{session_id}  # 获取会话分析历史
GET  /api/v1/analysis/{id}     # 获取特定分析结果
```

### 4.3 个性化方案接口

```
POST /api/v1/plan/generate     # 生成个性化方案（需要session_id）
GET  /api/v1/plan/templates    # 获取方案模板
GET  /api/v1/plan/history/{session_id}      # 获取会话方案历史
```

### 4.4 营养数据接口

```
GET  /api/v1/nutrition/foods   # 获取食物数据库
GET  /api/v1/nutrition/search  # 搜索食物
GET  /api/v1/nutrition/{food}  # 获取特定食物营养信息
```

## 数据库设计

### 5.1 会话表 (sessions) - Redis存储
```json
{
    "session_id": "uuid",
    "created_at": "timestamp",
    "last_active": "timestamp",
    "temp_config": {
        "health_goal": "减脂/增肌/保持健康",
        "dietary_needs": ["素食", "低碳水"],
        "preferences": {}
    },
    "ttl": 86400  // 24小时过期
}
```

### 5.2 分析记录表 (analysis_records) - PostgreSQL存储
```sql
CREATE TABLE analysis_records (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(36) NOT NULL,
    image_path VARCHAR(255) NOT NULL,
    user_description TEXT,
    identified_foods JSONB,
    nutrition_data JSONB,
    analysis_result JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

### 5.3 个性化方案表 (personalized_plans) - PostgreSQL存储
```sql
CREATE TABLE personalized_plans (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(36) NOT NULL,
    analysis_id INTEGER REFERENCES analysis_records(id),
    health_goal VARCHAR(50),
    dietary_needs JSONB,
    goal_analysis TEXT,
    recommended_recipes JSONB,
    workout_plan TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

### 5.4 营养数据表 (nutrition_database) - PostgreSQL存储
```sql
CREATE TABLE nutrition_database (
    id SERIAL PRIMARY KEY,
    food_name VARCHAR(100) NOT NULL,
    food_name_en VARCHAR(100),
    food_name_zh VARCHAR(100),
    calories_per_100g FLOAT,
    protein_per_100g FLOAT,
    fat_per_100g FLOAT,
    carbs_per_100g FLOAT,
    fiber_per_100g FLOAT,
    sugar_per_100g FLOAT,
    sodium_per_100g FLOAT,
    category VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

## 前端页面设计

### 6.1 页面结构

```
src/
├── components/           # 公共组件
│   ├── Layout/          # 布局组件
│   ├── Upload/          # 图片上传组件
│   ├── Analysis/        # 分析结果组件
│   ├── Charts/          # 图表组件
│   ├── Session/         # 会话管理组件
│   └── Common/          # 通用组件
├── views/               # 页面组件
│   ├── Home/            # 首页
│   ├── Analysis/        # 分析页面
│   ├── History/         # 会话历史记录
│   └── Settings/        # 临时设置页面
├── store/               # 状态管理
├── router/              # 路由配置
├── api/                 # API接口
├── utils/               # 工具函数
└── assets/              # 静态资源
```

### 6.2 主要页面功能

#### 6.2.1 首页 (Home)
- 系统介绍和功能展示
- 快速开始分析入口（自动创建会话）
- 功能特性展示

#### 6.2.2 分析页面 (Analysis)
- 图片上传区域
- 实时分析进度显示
- 营养成分可视化展示
- 个性化方案生成
- 临时健康目标设置

#### 6.2.3 历史记录页面 (History)
- 当前会话的分析历史列表
- 数据筛选和搜索
- 营养趋势图表（会话内）
- 详细记录查看

#### 6.2.4 设置页面 (Settings)
- 临时健康目标设置
- 饮食偏好配置
- 会话数据管理
- 系统使用说明

## 部署方案

### 7.1 Docker环境部署（推荐）

**环境要求：**
- Docker Desktop
- Docker Compose

**快速启动：**
```bash
# 1. 启动数据库服务
docker-compose up -d postgres redis

# 2. 启动开发工具（可选）
docker-compose --profile dev up -d pgadmin redis-commander

# 3. 查看服务状态
docker-compose ps
```

**服务访问信息：**
- **PostgreSQL:** localhost:5432
  - 数据库: nutrimind
  - 用户名: nutrimind_user
  - 密码: nutrimind_pass
- **Redis:** localhost:6379
  - 密码: nutrimind_redis_pass
- **PgAdmin:** http://localhost:8080 (开发环境)
  - 邮箱: admin@nutrimind.com
  - 密码: admin123
- **Redis Commander:** http://localhost:8081 (开发环境)

### 7.2 开发环境
- **前端：** Vite开发服务器 (localhost:3000)
- **后端：** FastAPI开发服务器 (localhost:8000)
- **数据库：** Docker PostgreSQL + Docker Redis
- **AI模型：** 本地模型服务

**部署步骤：**
1. 克隆项目代码
2. 启动数据库服务：`./start-services.bat`
3. 复制环境配置：`cp .env.example .env`
4. 安装前端依赖：`npm install`
5. 安装后端依赖：`pip install -r requirements.txt`
6. 启动后端服务：`uvicorn main:app --reload`
7. 启动前端服务：`npm run dev`

### 7.3 生产环境
- **前端：** Nginx静态文件服务
- **后端：** Gunicorn + FastAPI
- **数据库：** PostgreSQL 15 + Redis服务
- **负载均衡：** Nginx反向代理
- **容器化：** Docker + Docker Compose
- **开发工具：** PgAdmin、Redis Commander（可选）

### 7.3 CI/CD流程
```
代码提交 → 自动测试 → 构建镜像 → 部署到测试环境 → 人工验证 → 部署到生产环境
```

## 开发计划

### 8.1 第一阶段：基础架构搭建 (1周)
- [ ] 后端FastAPI项目初始化
- [ ] SQLite数据库设计和初始化
- [ ] 前端Vue.js项目初始化
- [ ] 会话管理系统实现
- [ ] Redis缓存配置

### 8.2 第二阶段：核心功能迁移 (1-2周)
- [ ] 图像识别API接口开发
- [ ] 营养分析逻辑迁移
- [ ] 前端图片上传组件
- [ ] 分析结果展示页面
- [ ] 会话历史记录功能

### 8.3 第三阶段：高级功能实现 (1-2周)
- [ ] 个性化方案生成API
- [ ] 数据可视化图表
- [ ] 响应式设计优化
- [ ] 临时设置功能
- [ ] 性能优化和缓存

### 8.4 第四阶段：测试和部署 (1周)
- [ ] 功能测试和bug修复
- [ ] 用户体验优化
- [ ] Docker容器化部署
- [ ] 文档编写和交付
- [ ] 演示准备

## 风险评估与应对

### 9.1 技术风险
- **AI模型迁移风险：** 确保BLIP模型在新架构下正常运行
- **数据迁移风险：** 制定详细的数据迁移和备份方案
- **性能风险：** 进行充分的性能测试和优化

### 9.2 时间风险
- **开发进度风险：** 采用敏捷开发，分阶段交付
- **测试时间风险：** 并行开发和测试，提前发现问题

### 9.3 应对措施
- 建立每日站会和周报制度
- 设置关键节点检查
- 准备备选技术方案
- 建立代码审查机制

## 总结

本需求文档详细规划了膳知（NutriMind）系统从Streamlit单体应用向前后端分离架构的改造方案。通过采用Vue.js + FastAPI + PostgreSQL的现代化技术栈，结合Docker容器化部署和匿名会话模式，系统将获得以下优势：

**技术优势：**
- 前后端分离，架构清晰，易于维护
- PostgreSQL强大的数据处理能力，支持JSONB等高级特性
- Docker容器化部署，环境一致性好，部署简单
- 匿名会话模式，无需复杂的用户管理
- 现代化前端界面，用户体验优秀

**开发优势：**
- 开发周期缩短至4-5周，适合毕业设计时间要求
- 技术栈成熟稳定，学习成本低
- 一键启动数据库服务，开发环境配置简单
- 专注核心AI功能，避免复杂的用户系统
- 提供完整的开发工具支持（PgAdmin、Redis Commander）

**部署优势：**
- Docker Compose一键部署数据库服务
- 环境配置标准化，避免"在我机器上能跑"的问题
- 支持开发和生产环境的灵活切换
- 数据持久化和备份策略完善

整个改造过程预计需要4-5周时间，分四个阶段逐步实施。通过采用匿名会话模式和Docker容器化部署，大大简化了系统复杂度和环境配置，让你能够专注于核心的AI营养分析功能，为毕业设计提供一个技术先进、功能完善且易于实现的智能营养分析系统。