import pandas as pd
from PIL import Image
import torch
from fuzzywuzzy import fuzz
from googletrans import Translator
from transformers import BlipProcessor, BlipForConditionalGeneration

class VisionAgent:
    def __init__(self, model_path):
        print(f"Initializing VisionAgent with local BLIP model from: {model_path}")
        try:
            self.processor = BlipProcessor.from_pretrained(model_path)
            self.model     = BlipForConditionalGeneration.from_pretrained(model_path)
            self.translator= Translator()          # ← 新增
            print("Local BLIP model loaded successfully!")
        except Exception as e:
            print(f"FATAL ERROR loading local BLIP model: {e}")
            self.model = None

    # ------------ 新增：中文→英文 ------------
    def _translate_if_zh(self, text: str) -> str:
        """中文→英文；失败或不含中文时原样返回。"""
        if not text or not any('\u4e00' <= c <= '\u9fff' for c in text):
            return text
        try:
            # 明确指定源语言为中文
            en = self.translator.translate(text, src='zh-cn', dest='en').text
            print(f">>> 翻译后英文提示: {en}")
            return en
        except Exception as e:
            print(f"[WARN] translate failed: {e}")
            # 翻译失败时，提供英文描述作为备选
            return f"Chinese food dish: {text}"

    # ------------ 原 _parse_model_output 不动 ------------
    def _parse_model_output(self, generated_text, user_text=""):
        """解析BLIP模型输出，提取食物名称"""
        food_phrases = []
        
        # 如果模型输出为空或过短，优先使用用户输入
        if not generated_text or len(generated_text.strip()) < 3:
            if user_text:
                print(f">>> 模型输出过短，使用用户输入: {user_text}")
                food_phrases.extend(self._extract_food_from_text(user_text))
            return food_phrases if food_phrases else ["未识别"]
        
        # 处理模型输出
        model_foods = self._extract_food_from_text(generated_text)
        food_phrases.extend(model_foods)
        
        # 如果模型输出结果不理想，也加入用户输入作为备选
        if user_text and (not model_foods or len(model_foods) == 1 and len(model_foods[0]) < 3):
            print(f">>> 模型输出不理想，补充用户输入: {user_text}")
            user_foods = self._extract_food_from_text(user_text)
            food_phrases.extend(user_foods)
        
        return food_phrases if food_phrases else [generated_text.strip()]
    
    def _extract_food_from_text(self, text):
        """从文本中提取食物相关词汇"""
        if not text:
            return []
        
        # 移除常见的非食物词汇（英文）
        remove_words_en = ['a', 'an', 'the', 'of', 'with', 'and', 'or', 'in', 'on', 'at', 'to', 'for', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'must', 'shall', 'plate', 'bowl', 'dish', 'food', 'meal', 'image', 'picture', 'photo', 'chinese']
        
        # 移除常见的非食物词汇（中文）
        remove_words_zh = ['这是', '的', '我', '吃', '了', '在', '有', '很', '非常', '特别', '今天', '昨天', '明天', '早上', '中午', '晚上', '早餐', '午餐', '晚餐', '图片', '照片', '盘子', '碗']
        
        # 分割文本并清理
        text_clean = text.lower()
        for punct in [',', '.', '!', '?', '，', '。', '！', '？', '、']:
            text_clean = text_clean.replace(punct, ' ')
        
        words = text_clean.split()
        
        # 过滤词汇
        food_words = []
        for word in words:
            word = word.strip()
            if (word and len(word) > 1 and 
                word not in remove_words_en and 
                word not in remove_words_zh):
                food_words.append(word)
        
        # 如果没有找到有效词汇，返回原始文本
        if not food_words:
            return [text.strip()]
        
        # 生成食物短语组合
        food_phrases = []
        
        # 添加单个词汇
        food_phrases.extend(food_words)
        
        # 添加两个词的组合
        for i in range(len(food_words) - 1):
            phrase = f"{food_words[i]} {food_words[i+1]}"
            food_phrases.append(phrase)
        
        # 添加三个词的组合
        if len(food_words) >= 3:
            for i in range(len(food_words) - 2):
                phrase = f"{food_words[i]} {food_words[i+1]} {food_words[i+2]}"
                food_phrases.append(phrase)
        
        # 对于中文，也尝试整句匹配
        if any('\u4e00' <= c <= '\u9fff' for c in text):
            food_phrases.append(text.strip())
        
        return food_phrases

    # ------------ 修改 identify：仅加 2 行 ------------
    def identify(self, image_path: str, user_text: str) -> list:
        if not self.model:
            return ["错误：BLIP模型未能成功加载。"]
        try:
            image = Image.open(image_path).convert("RGB")

            # ↓↓↓ 方案 B 核心：中文提示先翻译 ↓↓↓
            user_text = self._translate_if_zh(user_text)
            # ↑↑↑ 翻译结束 ↑↑↑

            if user_text:
                print(f">>> Using user text prompt: {user_text}")
                inputs = self.processor(images=image, text=user_text, return_tensors="pt")
            else:
                print(">>> No text prompt, using image only.")
                inputs = self.processor(images=image, return_tensors="pt")

            out = self.model.generate(**inputs, max_new_tokens=50)
            decoded_text = self.processor.decode(out[0], skip_special_tokens=True).strip()
            print(f"Model raw response: {decoded_text}")
            food_list = self._parse_model_output(decoded_text, user_text)
            print(f"Parsed food list: {food_list}")
            return food_list
        except Exception as e:
            print(f"Error during BLIP model inference: {e}")
            return [f"错误：模型分析时发生错误: {e}"]

# --- 后续代码完全不变，无需修改 ---
class NutritionAgent:
    def __init__(self, db_path):
        print(f"Initializing NutritionAgent with database: {db_path}")
        try:
            self.df = pd.read_csv(db_path)
            self.df.rename(columns={'calories': 'calories_100g', 'protein': 'protein_100g', 'fat': 'fat_100g',
                                    'carbs': 'carbs_100g'}, inplace=True)
        except FileNotFoundError:
            self.df = None

    def query(self, food_name: str) -> dict:
        if self.df is None: return None
        self.df['score'] = self.df['food_name'].apply(lambda x: fuzz.token_set_ratio(x.lower(), food_name.lower()))
        best_match = self.df.loc[self.df['score'].idxmax()]
        if best_match['score'] < 80: return None
        return best_match.to_dict()


class MockHealthGoalAgent:
    def analyze(self, goal, dietary_needs, meal_nutrition):
        report = f"分析用户目标：【{goal}】和特殊需求：【{', '.join(dietary_needs)}】。\n"
        if goal == "减脂":
            report += f"此餐总热量为 {meal_nutrition['calories_100g']:.1f} kcal..."
        elif goal == "增肌":
            report += f"此餐总蛋白质为 {meal_nutrition['protein_100g']:.1f}g..."
        else:
            report += "建议保持均衡饮食。"
        return report


class MockDietPlannerAgent:
    def recommend_recipes(self, goal):
        if goal == "减脂":
            return ["早餐：燕麦粥配蓝莓", "午餐：烤三文鱼配藜麦沙拉", "晚餐：清蒸蔬菜"]
        elif goal == "增肌":
            return ["早餐：鸡蛋白、全麦面包和牛奶", "午餐：烤鸡胸肉、西兰花和红薯", "晚餐：瘦牛肉配杂豆"]
        return ["请参考中国居民膳食指南进行搭配。"]


class MockFitnessAgent:
    def recommend_workout(self, goal, meal_calories):
        report = f"为了配合您的【{goal}】目标，并消耗部分餐食热量({meal_calories:.1f} kcal)，建议进行以下运动：\n"
        if goal == "减脂":
            report += "- 有氧运动：慢跑30分钟。\n- 力量训练：每周进行3次全身力量训练。"
        elif goal == "增肌":
            report += "- 力量训练：专注于大肌群训练。\n- 补充运动：训练后进行拉伸。"
        else:
            report += "- 日常活动：保持每日步行8000步以上。"
        return report


class Orchestrator:
    def __init__(self, model_path, db_path, config_path="config.json"):
        # 基础智能体
        self.vision_agent = VisionAgent(model_path=model_path)
        self.nutrition_agent = NutritionAgent(db_path=db_path)
        
        # 初始化火山方舟API
        from volcengine_api import VolcengineAPI
        self.api = VolcengineAPI(config_path)
        
        # 初始化上下文
        from context import AnalysisContext
        self.context = AnalysisContext()
        
        # 实际智能体（基于大模型）
        from real_agents import HealthGoalAgent, DietPlannerAgent, FitnessAgent
        self.health_goal_agent = HealthGoalAgent(self.api)
        self.diet_planner_agent = DietPlannerAgent(self.api)
        self.fitness_agent = FitnessAgent(self.api)
        
        # 保留Mock智能体作为备用
        self.mock_health_goal_agent = MockHealthGoalAgent()
        self.mock_diet_planner_agent = MockDietPlannerAgent()
        self.mock_fitness_agent = MockFitnessAgent()

    def run_initial_analysis(self, image_path, user_text):
        # 更新上下文中的图像路径
        self.context.image_path = image_path
        
        # 识别食物
        food_phrases = self.vision_agent.identify(image_path, user_text)
        self.context.image_caption = " ".join(food_phrases)  # 简单合并作为图像描述
        
        total_nutrition = {'calories_100g': 0, 'protein_100g': 0, 'fat_100g': 0, 'carbs_100g': 0}
        found_foods = []
        matched_phrases = set()  # 记录已匹配的短语，避免重复

        # 按长度排序，优先匹配更长的短语（更完整的食物名称）
        sorted_phrases = sorted(food_phrases, key=len, reverse=True)
        
        for phrase in sorted_phrases:
            # 跳过已经被更长短语匹配过的词汇
            if any(phrase in matched for matched in matched_phrases):
                continue
                
            info = self.nutrition_agent.query(phrase)
            if info and info['score'] >= 80:
                print(f"Match found: '{phrase}' -> '{info['food_name']}' (score: {info['score']})")
                if info['food_name'] not in found_foods:
                    found_foods.append(info['food_name'])
                    matched_phrases.add(phrase)
                    
                    # 更新上下文中的营养信息
                    self.context.update_nutrition_info(info['food_name'], {
                        'calories_100g': info.get('calories_100g', 0),
                        'protein_100g': info.get('protein_100g', 0),
                        'fat_100g': info.get('fat_100g', 0),
                        'carbs_100g': info.get('carbs_100g', 0)
                    })
                    
                    # 更新总营养
                    for key in total_nutrition:
                        total_nutrition[key] += info.get(key, 0)
                    
                    # 标记包含此短语的其他短语，避免重复匹配
                    for other_phrase in food_phrases:
                        if phrase in other_phrase and phrase != other_phrase:
                            matched_phrases.add(other_phrase)

        # 如果没有找到任何匹配，尝试单词匹配
        if not found_foods:
            print(">>> 没有找到完整匹配，尝试单词匹配...")
            words = set()
            for phrase in food_phrases:
                words.update(phrase.split())
            
            for word in words:
                if len(word) > 2:  # 只匹配长度大于2的单词
                    info = self.nutrition_agent.query(word)
                    if info and info['score'] >= 70:  # 降低阈值
                        print(f"Word match found: '{word}' -> '{info['food_name']}' (score: {info['score']})")
                        if info['food_name'] not in found_foods:
                            found_foods.append(info['food_name'])
                            
                            # 更新上下文中的营养信息
                            self.context.update_nutrition_info(info['food_name'], {
                                'calories_100g': info.get('calories_100g', 0),
                                'protein_100g': info.get('protein_100g', 0),
                                'fat_100g': info.get('fat_100g', 0),
                                'carbs_100g': info.get('carbs_100g', 0)
                            })
                            
                            # 更新总营养
                            for key in total_nutrition:
                                total_nutrition[key] += info.get(key, 0)

        # 更新上下文中的识别食物
        self.context.identified_foods = found_foods if found_foods else food_phrases
        self.context.total_nutrition = total_nutrition
        
        return {"identified_foods": self.context.identified_foods, "total_nutrition": self.context.total_nutrition}

    def generate_personalized_plan(self, goal, needs, meal_nutrition, use_mock=False):
        # 更新上下文中的用户目标和需求
        self.context.health_goal = goal
        self.context.dietary_needs = needs
        
        if use_mock:
            # 使用Mock智能体（不依赖外部API，用于测试）
            analysis = self.mock_health_goal_agent.analyze(goal, needs, meal_nutrition)
            recipes = self.mock_diet_planner_agent.recommend_recipes(goal)
            workout = self.mock_fitness_agent.recommend_workout(goal, meal_nutrition['calories_100g'])
        else:
            # 使用实际智能体（基于大模型）
            try:
                # 健康目标分析
                analysis = self.health_goal_agent.analyze(self.context)
                
                # 膳食规划
                recipes = self.diet_planner_agent.recommend_recipes(self.context)
                
                # 运动建议
                workout = self.fitness_agent.recommend_workout(self.context)
            except Exception as e:
                print(f"使用实际智能体时出错: {e}，回退到Mock智能体")
                # 出错时回退到Mock智能体
                analysis = self.mock_health_goal_agent.analyze(goal, needs, meal_nutrition)
                recipes = self.mock_diet_planner_agent.recommend_recipes(goal)
                workout = self.mock_fitness_agent.recommend_workout(goal, meal_nutrition['calories_100g'])
        
        # 将分析结果添加到历史记录
        self.context.add_to_history()
        
        return {"goal_analysis": analysis, "recommended_recipes": recipes, "workout_plan": workout}