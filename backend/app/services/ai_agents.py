"""
AI智能代理实现
"""
import asyncio
from typing import Dict, Any, List
from app.services.volcengine_api import VolcengineAPI

class AnalysisContext:
    """分析上下文，用于在不同Agent之间传递信息 - 中央情报板"""
    
    def __init__(self):
        # 基础信息
        self.image_path: str = ""
        self.image_caption: str = ""
        self.identified_foods: List[str] = []
        self.total_nutrition: Dict[str, float] = {}
        self.nutrition_details: Dict[str, Dict] = {}
        self.health_goal: str = ""
        self.dietary_needs: List[str] = []
        self.user_preferences: Dict[str, Any] = {}
        self.analysis_history: List[Dict] = []
        
        # Agent流水线中间结果存储 - 各Agent的"批注"
        self.agent_results: Dict[str, Any] = {
            "health_analysis": None,      # 营养分析师的专业意见
            "diet_recommendations": None,  # 膳食规划师的建议
            "fitness_plan": None          # 健身教练的方案
        }
        
        # 流水线状态跟踪
        self.pipeline_stage: str = "initialized"  # initialized -> health_analysis -> diet_planning -> fitness_planning -> completed
        self.processing_log: List[str] = []       # 处理日志，记录每个阶段的完成情况
    
    def update_nutrition_info(self, food_name: str, nutrition: Dict[str, float]):
        """更新营养信息"""
        self.nutrition_details[food_name] = nutrition
    
    def add_to_history(self):
        """将当前分析添加到历史记录"""
        self.analysis_history.append({
            "foods": self.identified_foods.copy(),
            "nutrition": self.total_nutrition.copy(),
            "goal": self.health_goal,
            "needs": self.dietary_needs.copy()
        })
    
    def add_agent_result(self, agent_name: str, result: Any):
        """添加Agent的分析结果到情报板"""
        self.agent_results[agent_name] = result
        self.processing_log.append(f"{agent_name} 分析完成")
        
    def get_previous_results(self) -> str:
        """获取之前Agent的分析结果，用于后续Agent参考"""
        previous_results = []
        
        if self.agent_results["health_analysis"]:
            previous_results.append(f"**营养分析师的专业意见**：\n{self.agent_results['health_analysis']}")
            
        if self.agent_results["diet_recommendations"]:
            diet_text = "\n".join(self.agent_results["diet_recommendations"]) if isinstance(self.agent_results["diet_recommendations"], list) else str(self.agent_results["diet_recommendations"])
            previous_results.append(f"**膳食规划师的建议**：\n{diet_text}")
            
        return "\n\n".join(previous_results) if previous_results else ""
    
    def update_pipeline_stage(self, stage: str):
        """更新流水线阶段"""
        self.pipeline_stage = stage
        self.processing_log.append(f"进入阶段: {stage}")

class HealthGoalAgent:
    """健康目标分析代理"""
    
    def __init__(self, api_client: VolcengineAPI):
        self.api = api_client
    
    async def analyze(self, context: AnalysisContext) -> str:
        """分析用户的健康目标和当前饮食状况 - 专业营养分析师"""
        
        # 构建分析提示
        foods_str = "、".join(context.identified_foods) if context.identified_foods else "未识别到具体食物"
        nutrition_str = f"总热量: {context.total_nutrition.get('calories_100g', 0):.1f}kcal, " \
                       f"蛋白质: {context.total_nutrition.get('protein_100g', 0):.1f}g, " \
                       f"脂肪: {context.total_nutrition.get('fat_100g', 0):.1f}g, " \
                       f"碳水化合物: {context.total_nutrition.get('carbs_100g', 0):.1f}g"
        
        dietary_needs_str = "、".join(context.dietary_needs) if context.dietary_needs else "无特殊需求"
        
        # 构建营养目标信息
        nutrition_goals_str = ""
        if context.user_preferences:
            goals = []
            if context.user_preferences.get('calorie_goal'):
                goals.append(f"每日热量目标: {context.user_preferences['calorie_goal']}kcal")
            if context.user_preferences.get('protein_goal'):
                goals.append(f"蛋白质目标: {context.user_preferences['protein_goal']}g")
            if context.user_preferences.get('fat_goal'):
                goals.append(f"脂肪目标: {context.user_preferences['fat_goal']}g")
            nutrition_goals_str = "、".join(goals) if goals else "未设置具体营养目标"
        else:
            nutrition_goals_str = "未设置具体营养目标"
        
        messages = [
            {
                "role": "system",
                "content": """你是一位资深的注册营养师(RD)和临床营养专家，拥有丰富的营养评估和膳食指导经验。你的任务是对用户当前的饮食状况进行专业的营养分析，为后续的膳食规划师和健身教练提供科学依据。

请以专业营养师的视角，运用营养学原理和临床经验，对用户的饮食状况进行深入分析。你的分析将成为整个健康方案制定的基础。"""
            },
            {
                "role": "user",
                "content": f"""
**营养分析委托书**

请对以下用户进行专业营养评估：

**用户健康目标**: {context.health_goal}
**营养目标设定**: {nutrition_goals_str}
**特殊饮食需求**: {dietary_needs_str}
**当前餐食**: {foods_str}
**本餐营养成分**: {nutrition_str}

**请提供专业营养分析报告，包含以下要点：**

1. **营养摄入评估**：基于营养学原理，分析当前摄入与健康目标的匹配度
2. **营养素平衡分析**：评估三大营养素比例、微量营养素充足性
3. **代谢影响评估**：分析当前饮食对目标代谢状态的影响
4. **营养缺口识别**：指出需要补充或调整的营养素
5. **专业建议**：为膳食规划师提供具体的营养调整方向

请用专业术语结合通俗解释，确保分析的科学性和实用性，字数控制在400字以内。
"""
            }
        ]
        
        try:
            response = await self.api.chat_completion(messages, temperature=0.7, max_tokens=500)
            return response
        except Exception as e:
            print(f"健康目标分析失败: {e}")
            # 返回基于目标的详细建议
            if context.health_goal == "减脂":
                return f"""
**针对减脂目标的营养分析**：

**当前餐食评估**：
根据识别的食物（{foods_str}），当前餐食营养成分为：{nutrition_str}

**减脂建议**：
1. **热量控制**：建议每日热量摄入比消耗少300-500kcal，创造热量缺口
2. **蛋白质充足**：保证每公斤体重摄入1.2-1.6g蛋白质，维持肌肉量
3. **碳水适量**：选择复合碳水化合物，避免精制糖类
4. **健康脂肪**：适量摄入不饱和脂肪酸，如坚果、橄榄油

**餐食建议**：
- 增加蔬菜比例，提供饱腹感和维生素
- 控制精制碳水摄入，选择全谷物
- 保证充足水分摄入，促进新陈代谢
"""
            elif context.health_goal == "增肌":
                return f"""
**针对增肌目标的营养分析**：

**当前餐食评估**：
根据识别的食物（{foods_str}），当前餐食营养成分为：{nutrition_str}

**增肌建议**：
1. **热量盈余**：每日热量摄入应超过消耗200-500kcal
2. **高蛋白摄入**：每公斤体重摄入1.6-2.2g蛋白质，支持肌肉合成
3. **碳水充足**：为训练提供能量，建议每公斤体重4-7g碳水
4. **训练后营养**：运动后30分钟内补充蛋白质和碳水

**餐食建议**：
- 增加优质蛋白质来源：鸡胸肉、鱼类、蛋类
- 选择复合碳水：燕麦、糙米、红薯
- 适量健康脂肪：坚果、牛油果
"""
            else:
                return f"""
**健康饮食营养分析**：

**当前餐食评估**：
根据识别的食物（{foods_str}），当前餐食营养成分为：{nutrition_str}

**均衡饮食建议**：
1. **营养均衡**：确保蛋白质、碳水化合物、脂肪比例合理
2. **多样化饮食**：每日摄入不同颜色的蔬果，获得全面营养
3. **适量原则**：控制总热量摄入，避免过量
4. **规律进食**：保持三餐规律，避免暴饮暴食

**健康提醒**：
- 多喝水，保持充足水分
- 减少加工食品摄入
- 注意食物新鲜度和卫生
- 配合适量运动维持健康
"""

    async def analyze_stream(self, context: AnalysisContext):
        """流式分析用户的健康目标和当前饮食状况"""
        import json
        
        # 构建分析提示
        foods_str = "、".join(context.identified_foods) if context.identified_foods else "未识别到具体食物"
        nutrition_str = f"总热量: {context.total_nutrition.get('calories_100g', 0):.1f}kcal, " \
                       f"蛋白质: {context.total_nutrition.get('protein_100g', 0):.1f}g, " \
                       f"脂肪: {context.total_nutrition.get('fat_100g', 0):.1f}g, " \
                       f"碳水化合物: {context.total_nutrition.get('carbs_100g', 0):.1f}g"
        
        dietary_needs_str = "、".join(context.dietary_needs) if context.dietary_needs else "无特殊需求"
        
        # 构建营养目标信息
        nutrition_goals_str = ""
        if context.user_preferences:
            goals = []
            if context.user_preferences.get('calorie_goal'):
                goals.append(f"每日热量目标: {context.user_preferences['calorie_goal']}kcal")
            if context.user_preferences.get('protein_goal'):
                goals.append(f"蛋白质目标: {context.user_preferences['protein_goal']}g")
            if context.user_preferences.get('fat_goal'):
                goals.append(f"脂肪目标: {context.user_preferences['fat_goal']}g")
            nutrition_goals_str = "、".join(goals) if goals else "未设置具体营养目标"
        else:
            nutrition_goals_str = "未设置具体营养目标"
        
        messages = [
            {
                "role": "system",
                "content": """你是一位资深的注册营养师(RD)和临床营养专家，拥有丰富的营养评估和膳食指导经验。你的任务是对用户当前的饮食状况进行专业的营养分析，为后续的膳食规划师和健身教练提供科学依据。

请以专业营养师的视角，运用营养学原理和临床经验，对用户的饮食状况进行深入分析。你的分析将成为整个健康方案制定的基础。"""
            },
            {
                "role": "user",
                "content": f"""
**营养分析委托书**

请对以下用户进行专业营养评估：

**用户健康目标**: {context.health_goal}
**营养目标设定**: {nutrition_goals_str}
**特殊饮食需求**: {dietary_needs_str}
**当前餐食**: {foods_str}
**本餐营养成分**: {nutrition_str}

**请提供专业营养分析报告，包含以下要点：**

1. **营养摄入评估**：基于营养学原理，分析当前摄入与健康目标的匹配度
2. **营养素平衡分析**：评估三大营养素比例、微量营养素充足性
3. **代谢影响评估**：分析当前饮食对目标代谢状态的影响
4. **营养缺口识别**：指出需要补充或调整的营养素
5. **专业建议**：为膳食规划师提供具体的营养调整方向

请用专业术语结合通俗解释，确保分析的科学性和实用性，字数控制在400字以内。
"""
            }
        ]
        
        try:
            # 使用流式API
            async for chunk in self.api.chat_completion_stream(messages, temperature=0.7, max_tokens=500):
                if chunk:
                    # 添加调试输出
                    print(f"[DEBUG] AI返回的原始chunk: {repr(chunk)}")
                    print(f"[DEBUG] chunk类型: {type(chunk)}")
                    print(f"[DEBUG] chunk编码: {chunk.encode('utf-8') if isinstance(chunk, str) else 'N/A'}")
                    
                    # 确保chunk是正确的UTF-8字符串
                    if isinstance(chunk, bytes):
                        chunk = chunk.decode('utf-8', errors='replace')
                    
                    json_data = {'stage': 'nutrition_analysis', 'content': chunk, 'streaming': True}
                    json_str = json.dumps(json_data, ensure_ascii=False)
                    print(f"[DEBUG] JSON输出: {repr(json_str)}")
                    
                    yield f"data: {json_str}\n\n"
        except Exception as e:
            print(f"流式健康目标分析失败: {e}")
            # 返回基于目标的详细建议
            fallback_content = ""
            if context.health_goal == "减脂":
                fallback_content = f"""
**针对减脂目标的营养分析**：

**当前餐食评估**：
根据识别的食物（{foods_str}），当前餐食营养成分为：{nutrition_str}

**减脂建议**：
1. **热量控制**：建议每日热量摄入比消耗少300-500kcal，创造热量缺口
2. **蛋白质充足**：保证每公斤体重摄入1.2-1.6g蛋白质，维持肌肉量
3. **碳水适量**：选择复合碳水化合物，避免精制糖类
4. **健康脂肪**：适量摄入不饱和脂肪酸，如坚果、橄榄油

**餐食建议**：
- 增加蔬菜比例，提供饱腹感和维生素
- 控制精制碳水摄入，选择全谷物
- 保证充足水分摄入，促进新陈代谢
"""
            elif context.health_goal == "增肌":
                fallback_content = f"""
**针对增肌目标的营养分析**：

**当前餐食评估**：
根据识别的食物（{foods_str}），当前餐食营养成分为：{nutrition_str}

**增肌建议**：
1. **热量盈余**：每日热量摄入应超过消耗200-500kcal
2. **高蛋白摄入**：每公斤体重摄入1.6-2.2g蛋白质，支持肌肉合成
3. **碳水充足**：为训练提供能量，建议每公斤体重4-7g碳水
4. **训练后营养**：运动后30分钟内补充蛋白质和碳水

**餐食建议**：
- 增加优质蛋白质来源：鸡胸肉、鱼类、蛋类
- 选择复合碳水：燕麦、糙米、红薯
- 适量健康脂肪：坚果、牛油果
"""
            else:
                fallback_content = f"""
**健康饮食营养分析**：

**当前餐食评估**：
根据识别的食物（{foods_str}），当前餐食营养成分为：{nutrition_str}

**均衡饮食建议**：
1. **营养均衡**：确保蛋白质、碳水化合物、脂肪比例合理
2. **多样化饮食**：每日摄入不同颜色的蔬果，获得全面营养
3. **适量原则**：控制总热量摄入，避免过量
4. **规律进食**：保持三餐规律，避免暴饮暴食

**健康提醒**：
- 多喝水，保持充足水分
- 减少加工食品摄入
- 注意食物新鲜度和卫生
- 配合适量运动维持健康
"""
            
            # 逐行输出fallback内容，避免中文字符被截断
            lines = fallback_content.strip().split('\n')
            for line in lines:
                if line.strip():  # 跳过空行
                    content = line + '\n'
                    yield f"data: {json.dumps({'stage': 'nutrition_analysis', 'content': content, 'streaming': True}, ensure_ascii=False)}\n\n"
                    await asyncio.sleep(0.1)  # 控制输出速度

class DietPlannerAgent:
    """膳食规划代理"""
    
    def __init__(self, api_client: VolcengineAPI):
        self.api = api_client
    
    async def recommend_recipes(self, context: AnalysisContext) -> List[str]:
        """推荐膳食方案 - 基于营养分析师的专业意见"""
        
        foods_str = "、".join(context.identified_foods) if context.identified_foods else "未识别到具体食物"
        dietary_needs_str = "、".join(context.dietary_needs) if context.dietary_needs else "无特殊需求"
        
        # 构建营养目标信息
        nutrition_goals_str = ""
        if context.user_preferences:
            goals = []
            if context.user_preferences.get('calorie_goal'):
                goals.append(f"每日热量目标: {context.user_preferences['calorie_goal']}kcal")
            if context.user_preferences.get('protein_goal'):
                goals.append(f"蛋白质目标: {context.user_preferences['protein_goal']}g")
            if context.user_preferences.get('fat_goal'):
                goals.append(f"脂肪目标: {context.user_preferences['fat_goal']}g")
            nutrition_goals_str = "、".join(goals) if goals else "未设置具体营养目标"
        else:
            nutrition_goals_str = "未设置具体营养目标"
        
        # 获取营养分析师的专业意见
        previous_analysis = context.get_previous_results()
        
        messages = [
            {
                "role": "system",
                "content": "你是一位专业的营养师和膳食规划师。你刚刚接到了营养分析师对用户当前饮食状况的专业分析报告。请基于这份分析报告和用户的健康目标，制定个性化的膳食方案。"
            },
            {
                "role": "user",
                "content": f"""
请为以下用户推荐膳食方案：

**健康目标**: {context.health_goal}
**营养目标**: {nutrition_goals_str}
**特殊饮食需求**: {dietary_needs_str}
**当前已摄入食物**: {foods_str}

{previous_analysis if previous_analysis else ""}

**请基于以上营养分析师的专业意见，制定膳食方案：**

1. 今日剩余餐次的食物搭配建议（针对已摄入食物进行营养补充）
2. 明日全天的膳食规划（确保营养均衡）
3. 每个建议都要简洁明了，包含具体的食物名称和大概分量
4. 特别关注营养分析师提到的营养缺口和改进建议
5. 确保推荐的膳食能够帮助用户达到设定的营养目标

请以列表形式返回，每条建议一行，格式如：
- 早餐：燕麦粥(40g) + 水煮蛋(1个) + 蓝莓(50g) [约300kcal]
- 午餐：烤三文鱼(120g) + 藜麦沙拉(80g) + 西兰花(150g) [约450kcal]

总共提供6-8条建议即可。
"""
            }
        ]
        
        try:
            response = await self.api.chat_completion(messages, temperature=0.8, max_tokens=800)
            # 解析响应，提取列表项
            lines = response.strip().split('\n')
            recipes = []
            for line in lines:
                line = line.strip()
                if line and (line.startswith('-') or line.startswith('•') or '：' in line):
                    # 清理格式符号
                    clean_line = line.lstrip('- •').strip()
                    if clean_line:
                        recipes.append(clean_line)
            
            return recipes if recipes else [response]
            
        except Exception as e:
            print(f"膳食规划失败: {e}")
            # 返回基于目标的详细膳食建议
            if context.health_goal == "减脂":
                return [
                    "早餐：燕麦粥(40g) + 水煮蛋(1个) + 蓝莓(50g) + 无糖豆浆(200ml)",
                    "上午加餐：苹果(1个中等大小)",
                    "午餐：烤鸡胸肉(100g) + 藜麦沙拉(80g) + 西兰花(150g) + 橄榄油(5ml)",
                    "下午加餐：无糖酸奶(150g) + 坚果(10g)",
                    "晚餐：清蒸鲈鱼(120g) + 蒸蛋羹(1个蛋) + 菠菜(100g)",
                    "睡前：温开水或无糖柠檬水",
                    "每日饮水：2000-2500ml，餐前半小时喝水有助控制食欲",
                    "烹饪建议：少油少盐，多用蒸煮炖的方式"
                ]
    
    async def recommend_recipes_stream(self, context: AnalysisContext):
        """流式推荐膳食方案"""
        import json
        
        foods_str = "、".join(context.identified_foods) if context.identified_foods else "未识别到具体食物"
        dietary_needs_str = "、".join(context.dietary_needs) if context.dietary_needs else "无特殊需求"
        
        # 构建营养目标信息
        nutrition_goals_str = ""
        if context.user_preferences:
            goals = []
            if context.user_preferences.get('calorie_goal'):
                goals.append(f"每日热量目标: {context.user_preferences['calorie_goal']}kcal")
            if context.user_preferences.get('protein_goal'):
                goals.append(f"蛋白质目标: {context.user_preferences['protein_goal']}g")
            if context.user_preferences.get('fat_goal'):
                goals.append(f"脂肪目标: {context.user_preferences['fat_goal']}g")
            nutrition_goals_str = "、".join(goals) if goals else "未设置具体营养目标"
        else:
            nutrition_goals_str = "未设置具体营养目标"
        
        # 获取营养分析师的专业意见
        previous_analysis = context.get_previous_results()
        
        messages = [
            {
                "role": "system",
                "content": "你是一位专业的营养师和膳食规划师。你刚刚接到了营养分析师对用户当前饮食状况的专业分析报告。请基于这份分析报告和用户的健康目标，制定个性化的膳食方案。"
            },
            {
                "role": "user",
                "content": f"""
请为以下用户推荐膳食方案：

**健康目标**: {context.health_goal}
**营养目标**: {nutrition_goals_str}
**特殊饮食需求**: {dietary_needs_str}
**当前已摄入食物**: {foods_str}

{previous_analysis if previous_analysis else ""}

**请基于以上营养分析师的专业意见，制定膳食方案：**

1. 今日剩余餐次的食物搭配建议（针对已摄入食物进行营养补充）
2. 明日全天的膳食规划（确保营养均衡）
3. 每个建议都要简洁明了，包含具体的食物名称和大概分量
4. 特别关注营养分析师提到的营养缺口和改进建议
5. 确保推荐的膳食能够帮助用户达到设定的营养目标

请以列表形式返回，每条建议一行，格式如：
- 早餐：燕麦粥(40g) + 水煮蛋(1个) + 蓝莓(50g) [约300kcal]
- 午餐：烤三文鱼(120g) + 藜麦沙拉(80g) + 西兰花(150g) [约450kcal]

总共提供6-8条建议即可。
"""
            }
        ]
        
        try:
            # 使用流式API
            async for chunk in self.api.chat_completion_stream(messages, temperature=0.8, max_tokens=800):
                if chunk:
                    yield f"data: {json.dumps({'stage': 'diet_planning', 'content': chunk, 'streaming': True}, ensure_ascii=False)}\n\n"
        except Exception as e:
            print(f"流式膳食规划失败: {e}")
            # 返回基于目标的详细膳食建议
            fallback_content = ""
            if context.health_goal == "减脂":
                fallback_content = """
- 早餐：燕麦粥(40g) + 水煮蛋(1个) + 蓝莓(50g) + 无糖豆浆(200ml)
- 上午加餐：苹果(1个中等大小)
- 午餐：烤鸡胸肉(100g) + 藜麦沙拉(80g) + 西兰花(150g) + 橄榄油(5ml)
- 下午加餐：无糖酸奶(150g) + 坚果(10g)
- 晚餐：清蒸鲈鱼(120g) + 蒸蛋羹(1个蛋) + 菠菜(100g)
- 睡前：温开水或无糖柠檬水
- 每日饮水：2000-2500ml，餐前半小时喝水有助控制食欲
- 烹饪建议：少油少盐，多用蒸煮炖的方式
"""
            elif context.health_goal == "增肌":
                fallback_content = """
- 早餐：全麦面包(2片) + 煎蛋(2个) + 牛奶(250ml) + 香蕉(1根)
- 上午加餐：坚果(20g) + 酸奶(200g)
- 午餐：瘦牛肉(150g) + 红薯(200g) + 西兰花(150g) + 橄榄油(10ml)
- 训练前：香蕉(1根) + 燕麦片(30g)
- 训练后：乳清蛋白粉(30g) + 葡萄(100g)
- 晚餐：三文鱼(150g) + 糙米饭(100g) + 混合蔬菜沙拉(200g)
- 睡前：酪蛋白或牛奶(250ml) + 坚果(15g)
- 每日饮水：3000ml以上，训练时适量补充电解质
"""
            else:
                fallback_content = """
- 早餐：全谷物燕麦(40g) + 鸡蛋(1个) + 牛奶(200ml) + 时令水果(100g)
- 上午加餐：坚果(15g) 或 水果(1份)
- 午餐：瘦肉/鱼类(100g) + 蔬菜(200g) + 糙米/全麦面条(80g)
- 下午加餐：酸奶(150g) 或 蔬菜沙拉
- 晚餐：鱼类/豆腐(100g) + 绿叶蔬菜(150g) + 少量主食(50g)
- 每日饮水：2000ml，餐间适量饮用
- 饮食原则：三餐规律，营养均衡，适量多样
- 烹饪建议：清淡少油，保持食物原味和营养
"""
            
            # 逐行输出fallback内容，避免中文字符被截断
            lines = fallback_content.strip().split('\n')
            for line in lines:
                if line.strip():  # 跳过空行
                    content = line + '\n'
                    yield f"data: {json.dumps({'stage': 'diet_planning', 'content': content, 'streaming': True}, ensure_ascii=False)}\n\n"
                    await asyncio.sleep(0.1)  # 控制输出速度

class FitnessAgent:
    """健身运动代理"""
    
    def __init__(self, api_client: VolcengineAPI):
        self.api = api_client
    
    async def recommend_workout(self, context: AnalysisContext) -> str:
        """推荐运动方案 - 基于营养分析和膳食规划的综合建议"""
        
        total_calories = context.total_nutrition.get('calories_100g', 0)
        
        # 获取前面两个Agent的分析结果
        previous_analysis = context.get_previous_results()
        
        messages = [
            {
                "role": "system",
                "content": "你是一位专业的健身教练和运动康复师。你刚刚收到了营养分析师对用户饮食状况的分析报告，以及膳食规划师制定的膳食方案。请基于这些专业建议，制定配套的运动方案。"
            },
            {
                "role": "user",
                "content": f"""
请为以下用户推荐运动方案：

**健康目标**: {context.health_goal}
**当前餐食热量**: {total_calories:.1f} kcal
**特殊需求**: {"、".join(context.dietary_needs) if context.dietary_needs else "无"}

{previous_analysis if previous_analysis else ""}

**请基于以上营养分析和膳食规划，制定配套运动方案：**

1. 针对该目标和当前营养摄入的运动类型建议
2. 具体的运动计划（包括时长、强度）
3. 运动时间安排建议（考虑膳食时间）
4. 运动前后的营养补充建议（配合膳食规划）
5. 注意事项和安全提醒

请确保运动方案与营养摄入和膳食规划形成良好的协同效应，字数控制在400字以内。
"""
            }
        ]
        
        try:
            response = await self.api.chat_completion(messages, temperature=0.7, max_tokens=400)
            return response
        except Exception as e:
            print(f"运动方案推荐失败: {e}")
            # 返回基于目标的详细运动建议
            if context.health_goal == "减脂":
                return f"""
**减脂运动方案**：

**有氧运动计划**：
- 周一、三、五：慢跑或快走 40-50分钟，心率保持在最大心率的65-75%
- 周二、四：HIIT高强度间歇训练 20-25分钟（4分钟高强度+2分钟恢复，重复4-5组）
- 周六：游泳或骑行 45-60分钟，中等强度
- 周日：休息或轻松瑜伽/拉伸

**力量训练**：
- 每周2-3次，每次30-40分钟
- 重点：复合动作（深蹲、硬拉、卧推、划船）
- 高次数低重量：12-15次/组，3-4组

**运动时间安排**：
- 最佳时间：早晨空腹或餐后2小时
- 运动前：轻食或香蕉补充能量
- 运动后：30分钟内补充蛋白质

**注意事项**：
- 每次运动前热身10分钟，运动后拉伸15分钟
- 保持心率监测，避免过度训练
- 充足睡眠7-8小时，促进脂肪燃烧
"""
            elif context.health_goal == "增肌":
                return f"""
**增肌训练方案**：

**力量训练计划**：
- 周一：胸部+三头肌（卧推、飞鸟、臂屈伸）
- 周二：背部+二头肌（引体向上、划船、弯举）
- 周三：腿部（深蹲、硬拉、腿举、小腿提踵）
- 周四：肩部+腹部（推举、侧平举、卷腹）
- 周五：全身复合训练
- 周六、日：休息或轻度有氧

**训练参数**：
- 重量：8-12RM（能完成8-12次的最大重量）
- 组数：每个动作3-4组
- 休息：组间休息60-90秒，动作间休息2-3分钟

**有氧运动**：
- 每周2次，每次20-30分钟中低强度
- 建议在力量训练后进行，或单独安排

**营养配合**：
- 训练前1小时：碳水+少量蛋白质
- 训练后30分钟：蛋白质+快速碳水
- 每日蛋白质：体重(kg) × 1.6-2.2g

**恢复建议**：
- 每个肌群训练后休息48-72小时
- 保证8小时优质睡眠
- 适当按摩和拉伸促进恢复
"""
            else:
                return f"""
**健康维护运动方案**：

**每周运动安排**：
- 周一、三、五：有氧运动30-40分钟（快走、慢跑、游泳任选）
- 周二、四：力量训练30分钟（全身性训练）
- 周六：户外活动或球类运动1小时
- 周日：瑜伽、太极或休息

**力量训练内容**：
- 上肢：俯卧撑、哑铃推举、划船动作
- 下肢：深蹲、弓步蹲、小腿提踵
- 核心：平板支撑、卷腹、俄罗斯转体
- 每个动作2-3组，12-15次

**运动强度**：
- 有氧运动：中等强度，能够正常对话
- 力量训练：感到肌肉疲劳但不过度
- 循序渐进，每周增加5-10%运动量

**健康提醒**：
- 运动前充分热身，运动后充分拉伸
- 保持运动的规律性和持续性
- 注意身体信号，适时调整强度
- 配合均衡饮食和充足睡眠
"""

    async def recommend_workout_stream(self, context: AnalysisContext):
        """流式推荐运动方案"""
        import json
        
        total_calories = context.total_nutrition.get('calories_100g', 0)
        
        # 获取前面两个Agent的分析结果
        previous_analysis = context.get_previous_results()
        
        messages = [
            {
                "role": "system",
                "content": "你是一位专业的健身教练和运动康复师。你刚刚收到了营养分析师对用户饮食状况的分析报告，以及膳食规划师制定的膳食方案。请基于这些专业建议，制定配套的运动方案。"
            },
            {
                "role": "user",
                "content": f"""
请为以下用户推荐运动方案：

**健康目标**: {context.health_goal}
**当前餐食热量**: {total_calories:.1f} kcal
**特殊需求**: {"、".join(context.dietary_needs) if context.dietary_needs else "无"}

{previous_analysis if previous_analysis else ""}

**请基于以上营养分析和膳食规划，制定配套运动方案：**

1. 针对该目标和当前营养摄入的运动类型建议
2. 具体的运动计划（包括时长、强度）
3. 运动时间安排建议（考虑膳食时间）
4. 运动前后的营养补充建议（配合膳食规划）
5. 注意事项和安全提醒

请确保运动方案与营养摄入和膳食规划形成良好的协同效应，字数控制在400字以内。
"""
            }
        ]
        
        try:
            # 使用流式API
            async for chunk in self.api.chat_completion_stream(messages, temperature=0.7, max_tokens=400):
                if chunk:
                    yield f"data: {json.dumps({'stage': 'fitness_planning', 'content': chunk, 'streaming': True}, ensure_ascii=False)}\n\n"
        except Exception as e:
            print(f"流式运动方案推荐失败: {e}")
            # 返回基于目标的详细运动建议
            fallback_content = ""
            if context.health_goal == "减脂":
                fallback_content = """
**减脂运动方案**：

**有氧运动计划**：
- 周一、三、五：慢跑或快走 40-50分钟，心率保持在最大心率的65-75%
- 周二、四：HIIT高强度间歇训练 20-25分钟（4分钟高强度+2分钟恢复，重复4-5组）
- 周六：游泳或骑行 45-60分钟，中等强度
- 周日：休息或轻松瑜伽/拉伸

**力量训练**：
- 每周2-3次，每次30-40分钟
- 重点：复合动作（深蹲、硬拉、卧推、划船）
- 高次数低重量：12-15次/组，3-4组

**运动时间安排**：
- 最佳时间：早晨空腹或餐后2小时
- 运动前：轻食或香蕉补充能量
- 运动后：30分钟内补充蛋白质

**注意事项**：
- 每次运动前热身10分钟，运动后拉伸15分钟
- 保持心率监测，避免过度训练
- 充足睡眠7-8小时，促进脂肪燃烧
"""
            elif context.health_goal == "增肌":
                fallback_content = """
**增肌训练方案**：

**力量训练计划**：
- 周一：胸部+三头肌（卧推、飞鸟、臂屈伸）
- 周二：背部+二头肌（引体向上、划船、弯举）
- 周三：腿部（深蹲、硬拉、腿举、小腿提踵）
- 周四：肩部+腹部（推举、侧平举、卷腹）
- 周五：全身复合训练
- 周六、日：休息或轻度有氧

**训练参数**：
- 重量：8-12RM（能完成8-12次的最大重量）
- 组数：每个动作3-4组
- 休息：组间休息60-90秒，动作间休息2-3分钟

**有氧运动**：
- 每周2次，每次20-30分钟中低强度
- 建议在力量训练后进行，或单独安排

**营养配合**：
- 训练前1小时：碳水+少量蛋白质
- 训练后30分钟：蛋白质+快速碳水
- 每日蛋白质：体重(kg) × 1.6-2.2g

**恢复建议**：
- 每个肌群训练后休息48-72小时
- 保证8小时优质睡眠
- 适当按摩和拉伸促进恢复
"""
            else:
                fallback_content = """
**健康维护运动方案**：

**每周运动安排**：
- 周一、三、五：有氧运动30-40分钟（快走、慢跑、游泳任选）
- 周二、四：力量训练30分钟（全身性训练）
- 周六：户外活动或球类运动1小时
- 周日：瑜伽、太极或休息

**力量训练内容**：
- 上肢：俯卧撑、哑铃推举、划船动作
- 下肢：深蹲、弓步蹲、小腿提踵
- 核心：平板支撑、卷腹、俄罗斯转体
- 每个动作2-3组，12-15次

**运动强度**：
- 有氧运动：中等强度，能够正常对话
- 力量训练：感到肌肉疲劳但不过度
- 循序渐进，每周增加5-10%运动量

**健康提醒**：
- 运动前充分热身，运动后充分拉伸
- 保持运动的规律性和持续性
- 注意身体信号，适时调整强度
- 配合均衡饮食和充足睡眠
"""
            
            # 逐行输出fallback内容，避免中文字符被截断
            lines = fallback_content.strip().split('\n')
            for line in lines:
                if line.strip():  # 跳过空行
                    content = line + '\n'
                    yield f"data: {json.dumps({'stage': 'fitness_planning', 'content': content, 'streaming': True}, ensure_ascii=False)}\n\n"
                    await asyncio.sleep(0.1)  # 控制输出速度

class PlanOrchestrator:
    """方案编排器，协调各个Agent生成完整的个性化方案"""
    
    def __init__(self, config_path: str = None):
        self.api = VolcengineAPI(config_path)
        self.health_goal_agent = HealthGoalAgent(self.api)
        self.diet_planner_agent = DietPlannerAgent(self.api)
        self.fitness_agent = FitnessAgent(self.api)
    
    async def generate_plan(self, context: AnalysisContext) -> Dict[str, Any]:
        """生成完整的个性化方案 - 流水线式协作"""
        try:
            # 第一站：营养分析师 (HealthGoalAgent)
            context.update_pipeline_stage("nutrition_analysis")
            health_analysis = await self.health_goal_agent.analyze(context)
            context.add_agent_result("health_analysis", health_analysis)
            
            # 第二站：膳食规划师 (DietPlannerAgent) - 基于营养分析师的意见
            context.update_pipeline_stage("diet_planning")
            diet_recommendations = await self.diet_planner_agent.recommend_recipes(context)
            context.add_agent_result("diet_recommendations", diet_recommendations)
            
            # 第三站：健身教练 (FitnessAgent) - 基于前两个Agent的建议
            context.update_pipeline_stage("fitness_planning")
            fitness_plan = await self.fitness_agent.recommend_workout(context)
            context.add_agent_result("fitness_plan", fitness_plan)
            
            # 完成流水线
            context.update_pipeline_stage("completed")
            
            return {
                "health_analysis": health_analysis,
                "diet_recommendations": diet_recommendations,
                "fitness_plan": fitness_plan,
                "generated_at": "刚刚",
                "status": "success"
            }
            
        except Exception as e:
            print(f"方案生成失败: {e}")
            return {
                "health_analysis": "方案生成遇到问题，请稍后重试",
                "diet_recommendations": ["请咨询专业营养师"],
                "fitness_plan": "请咨询专业健身教练",
                "generated_at": "刚刚",
                "status": "error",
                "error": str(e)
            }
    
    async def generate_plan_stream(self, context: AnalysisContext):
        """流式生成个性化方案 - 流水线式协作"""
        import json
        import asyncio
        
        try:
            # 第一站：营养分析师 (HealthGoalAgent) - 流式输出
            context.update_pipeline_stage("nutrition_analysis")
            yield f"data: {json.dumps({'stage': 'nutrition_analysis', 'message': '营养分析师正在分析您的健康目标和当前饮食状况...'}, ensure_ascii=False)}\n\n"
            
            health_analysis = ""
            async for chunk in self.health_goal_agent.analyze_stream(context):
                yield chunk
                # 提取内容用于后续阶段
                try:
                    chunk_data = json.loads(chunk.replace("data: ", ""))
                    if chunk_data.get('content'):
                        health_analysis += chunk_data['content']
                except:
                    pass
            
            context.add_agent_result("health_analysis", health_analysis)
            
            # 阶段完成标记
            yield f"data: {json.dumps({'stage': 'nutrition_analysis', 'message': '营养分析完成', 'completed': True}, ensure_ascii=False)}\n\n"
            
            # 第二站：膳食规划师 (DietPlannerAgent) - 流式输出
            context.update_pipeline_stage("diet_planning")
            yield f"data: {json.dumps({'stage': 'diet_planning', 'message': '膳食规划师正在基于营养分析制定个性化食谱...'}, ensure_ascii=False)}\n\n"
            
            diet_recommendations = ""
            async for chunk in self.diet_planner_agent.recommend_recipes_stream(context):
                yield chunk
                # 提取内容用于后续阶段
                try:
                    chunk_data = json.loads(chunk.replace("data: ", ""))
                    if chunk_data.get('content'):
                        diet_recommendations += chunk_data['content']
                except:
                    pass
            
            context.add_agent_result("diet_recommendations", diet_recommendations)
            
            # 阶段完成标记
            yield f"data: {json.dumps({'stage': 'diet_planning', 'message': '膳食方案完成', 'completed': True}, ensure_ascii=False)}\n\n"
            
            # 第三站：健身教练 (FitnessAgent) - 流式输出
            context.update_pipeline_stage("fitness_planning")
            yield f"data: {json.dumps({'stage': 'fitness_planning', 'message': '健身教练正在制定配套运动方案...'}, ensure_ascii=False)}\n\n"
            
            fitness_plan = ""
            async for chunk in self.fitness_agent.recommend_workout_stream(context):
                yield chunk
                # 提取内容用于后续阶段
                try:
                    chunk_data = json.loads(chunk.replace("data: ", ""))
                    if chunk_data.get('content'):
                        fitness_plan += chunk_data['content']
                except:
                    pass
            
            context.add_agent_result("fitness_plan", fitness_plan)
            
            # 阶段完成标记
            yield f"data: {json.dumps({'stage': 'fitness_planning', 'message': '运动方案完成', 'completed': True}, ensure_ascii=False)}\n\n"
            
            # 完成流水线
            context.update_pipeline_stage("completed")
            yield f"data: {json.dumps({'stage': 'completed', 'message': '个性化健康方案生成完成！'}, ensure_ascii=False)}\n\n"
            
        except Exception as e:
            print(f"流式生成方案失败: {e}")
            yield f"data: {json.dumps({'error': '生成方案时出现错误，请稍后重试'}, ensure_ascii=False)}\n\n"
    
    async def close(self):
        """关闭API连接"""
        await self.api.close()