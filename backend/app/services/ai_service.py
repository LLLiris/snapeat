"""
AI服务层 - 整合BLIP模型和营养分析
"""
import os
import pandas as pd
from typing import List, Dict, Any
from PIL import Image
from fuzzywuzzy import fuzz
from transformers import BlipProcessor, BlipForConditionalGeneration
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.nutrition import NutritionDatabase

class VisionService:
    """图像识别服务"""
    
    def __init__(self):
        self.processor = None
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """加载BLIP模型"""
        try:
            model_path = settings.BLIP_MODEL_PATH
            if not os.path.exists(model_path):
                raise FileNotFoundError(f"BLIP模型路径不存在: {model_path}")
            
            print(f"正在加载BLIP模型: {model_path}")
            self.processor = BlipProcessor.from_pretrained(model_path)
            self.model = BlipForConditionalGeneration.from_pretrained(model_path)
            print("BLIP模型加载成功!")
        except Exception as e:
            print(f"BLIP模型加载失败: {e}")
            self.model = None
    
    def identify_food(self, image_path: str, user_text: str = "") -> List[str]:
        """识别图像中的食物"""
        if not self.model:
            return ["模型未加载"]
        
        try:
            print(f"开始处理图片: {image_path}")
            
            # 优化图片预处理 - 调整图片大小以加速处理
            image = Image.open(image_path).convert("RGB")
            
            # 如果图片过大，先缩放以提高处理速度
            max_size = 512  # 限制最大尺寸
            if max(image.size) > max_size:
                ratio = max_size / max(image.size)
                new_size = tuple(int(dim * ratio) for dim in image.size)
                image = image.resize(new_size, Image.Resampling.LANCZOS)
                print(f"图片已缩放至: {new_size}")
            
            print("开始BLIP模型推理...")
            
            # 使用BLIP模型生成描述，优化推理参数
            inputs = self.processor(image, return_tensors="pt")
            
            # 优化生成参数以提高速度
            out = self.model.generate(
                **inputs, 
                max_length=30,  # 减少最大长度
                min_length=5,   # 设置最小长度
                num_beams=2,    # 减少beam search数量
                early_stopping=True,  # 启用早停
                do_sample=False  # 禁用采样以提高速度
            )
            
            generated_text = self.processor.decode(out[0], skip_special_tokens=True).strip()
            
            print(f"BLIP识别结果: {generated_text}")
            
            # 解析模型输出，提取食物名称
            food_names = self._parse_model_output(generated_text, user_text)
            print(f"最终识别的食物: {food_names}")
            return food_names
            
        except Exception as e:
            print(f"图像识别失败: {e}")
            return [user_text] if user_text else ["识别失败"]
    
    def _parse_model_output(self, generated_text: str, user_text: str = "") -> List[str]:
        """解析BLIP模型输出，提取食物名称"""
        food_phrases = []
        
        # 如果模型输出为空或过短，优先使用用户输入
        if not generated_text or len(generated_text.strip()) < 3:
            if user_text:
                print(f"模型输出过短，使用用户输入: {user_text}")
                food_phrases.extend(self._extract_food_from_text(user_text))
            return food_phrases if food_phrases else ["未识别"]
        
        # 处理模型输出
        model_foods = self._extract_food_from_text(generated_text)
        food_phrases.extend(model_foods)
        
        # 如果模型输出结果不理想，也加入用户输入作为备选
        if user_text and (not model_foods or len(model_foods) == 1 and len(model_foods[0]) < 3):
            print(f"模型输出不理想，补充用户输入: {user_text}")
            user_foods = self._extract_food_from_text(user_text)
            food_phrases.extend(user_foods)
        
        return food_phrases if food_phrases else [generated_text.strip()]
    
    def _extract_food_from_text(self, text: str) -> List[str]:
        """从文本中提取食物相关词汇"""
        if not text:
            return []
        
        # 扩展的非食物词汇列表
        remove_words = [
            # 英文常见词汇
            'a', 'an', 'the', 'of', 'with', 'and', 'or', 'in', 'on', 'at', 'to', 'for',
            'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
            'this', 'that', 'these', 'those', 'there', 'here', 'where', 'when', 'how',
            'what', 'who', 'which', 'why', 'can', 'could', 'will', 'would', 'should',
            'may', 'might', 'must', 'shall', 'do', 'does', 'did', 'done',
            # 容器和餐具
            'plate', 'bowl', 'dish', 'cup', 'glass', 'mug', 'spoon', 'fork', 'knife',
            'table', 'counter', 'surface', 'tray', 'container', 'box', 'bag',
            # 描述性词汇
            'food', 'meal', 'image', 'picture', 'photo', 'next', 'beside', 'near',
            'left', 'right', 'top', 'bottom', 'front', 'back', 'side', 'center',
            'large', 'small', 'big', 'little', 'white', 'black', 'red', 'green',
            'blue', 'yellow', 'brown', 'fresh', 'hot', 'cold', 'warm', 'delicious',
            # 中文常见词汇
            '这是', '的', '我', '吃', '了', '在', '有', '很', '非常', '特别',
            '图片', '照片', '盘子', '碗', '杯子', '玻璃', '桌子', '旁边', '左边', '右边'
        ]
        
        # 常见食物关键词（用于验证）
        food_keywords = [
            # 英文食物
            'bread', 'toast', 'milk', 'cheese', 'egg', 'meat', 'chicken', 'beef',
            'fish', 'rice', 'noodle', 'pasta', 'pizza', 'burger', 'sandwich',
            'apple', 'banana', 'orange', 'tomato', 'potato', 'carrot', 'onion',
            'salad', 'soup', 'cake', 'cookie', 'chocolate', 'coffee', 'tea',
            # 中文食物
            '面包', '牛奶', '鸡蛋', '米饭', '面条', '苹果', '香蕉', '西红柿', '土豆',
            '胡萝卜', '洋葱', '沙拉', '汤', '蛋糕', '饼干', '巧克力', '咖啡', '茶'
        ]
        
        # 清理文本
        text_clean = text.lower()
        for punct in [',', '.', '!', '?', '，', '。', '！', '？', '、', ':', ';']:
            text_clean = text_clean.replace(punct, ' ')
        
        words = text_clean.split()
        
        # 过滤词汇 - 更严格的过滤
        food_words = []
        for word in words:
            word = word.strip()
            if (word and len(word) > 2 and word not in remove_words and 
                not word.isdigit() and word.isalpha()):
                food_words.append(word)
        
        if not food_words:
            return []
        
        # 定义食物同义词组，避免重复识别
        food_synonyms = {
            'bread': ['toast', 'bread', 'loaf'],
            'milk': ['milk'],
            'egg': ['egg', 'eggs'],
            'cheese': ['cheese'],
            'meat': ['meat', 'beef', 'pork', 'chicken'],
            'fish': ['fish', 'salmon', 'tuna'],
            'rice': ['rice'],
            'noodle': ['noodle', 'noodles', 'pasta'],
            'apple': ['apple', 'apples'],
            'banana': ['banana', 'bananas'],
            'potato': ['potato', 'potatoes'],
            'tomato': ['tomato', 'tomatoes']
        }
        
        # 识别的食物类别
        identified_foods = set()
        
        # 1. 首先检查两词组合（优先级更高，如"toast bread"应该识别为面包）
        for i in range(len(food_words) - 1):
            word1, word2 = food_words[i], food_words[i+1]
            phrase = f"{word1} {word2}"
            
            # 检查组合是否匹配已知食物
            for main_food, synonyms in food_synonyms.items():
                if any(syn in phrase for syn in synonyms):
                    identified_foods.add(main_food)
                    break
        
        # 2. 然后检查单个词汇（但跳过已经通过组合识别的）
        for word in food_words:
            # 检查是否已经通过组合词识别了这个食物
            already_identified = False
            for main_food in identified_foods:
                if any(syn in word for syn in food_synonyms[main_food]):
                    already_identified = True
                    break
            
            if not already_identified:
                # 检查单词是否匹配已知食物
                for main_food, synonyms in food_synonyms.items():
                    if any(syn == word or word in syn for syn in synonyms):
                        identified_foods.add(main_food)
                        break
        
        # 3. 如果没有找到明确的食物，使用关键词匹配
        if not identified_foods:
            for word in food_words:
                if any(keyword in word or word in keyword for keyword in food_keywords):
                    identified_foods.add(word)
                    if len(identified_foods) >= 3:  # 限制数量
                        break
        
        # 转换为列表并返回
        result = list(identified_foods)
        return result[:3]  # 最多返回3个不同的食物类别

class NutritionService:
    """营养分析服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def analyze_nutrition(self, food_names: List[str]) -> Dict[str, Any]:
        """分析食物营养成分"""
        print(f"开始营养分析，输入食物: {food_names}")
        results = []
        total_nutrition = {
            "calories": 0,
            "protein": 0,
            "fat": 0,
            "carbohydrate": 0,
            "fiber": 0
        }
        
        # 预过滤：只分析可能是食物的词汇
        valid_foods = self._filter_valid_foods(food_names)
        print(f"过滤后的有效食物: {valid_foods}")
        
        for food_name in valid_foods:
            print(f"正在查询食物: {food_name}")
            nutrition_data = self._query_nutrition(food_name)
            print(f"查询结果: {nutrition_data}")
            if nutrition_data and nutrition_data.get("status") != "not_found":
                results.append(nutrition_data)
                print(f"添加到结果: {food_name}")
                # 累加营养成分（假设每种食物100g）
                for key in total_nutrition:
                    if key in nutrition_data and nutrition_data[key] is not None:
                        total_nutrition[key] += nutrition_data[key]
            else:
                print(f"食物未找到或状态为not_found: {food_name}")
        
        # 格式化总营养数据以匹配TotalNutrition模式的字段名
        formatted_total_nutrition = {
            "calories": total_nutrition["calories"],
            "protein": total_nutrition["protein"],
            "fat": total_nutrition["fat"],
            "carbohydrate": total_nutrition["carbohydrate"],
            "fiber": total_nutrition["fiber"]
        }
        
        return {
            "recognized_foods": results,
            "total_nutrition": formatted_total_nutrition,
            "food_count": len(results)
        }
    
    def _filter_valid_foods(self, food_names: List[str]) -> List[str]:
        """过滤有效的食物词汇，确保只返回真正的食物"""
        # 明确的非食物词汇
        non_food_words = {
            'next', 'glass', 'cup', 'plate', 'bowl', 'table', 'background',
            'on', 'in', 'with', 'and', 'or', 'the', 'a', 'an', 'is', 'are',
            'sitting', 'placed', 'filled', 'contains', 'holding', 'image', 'picture', 'photo',
            'to', 'of', 'at', 'by', 'for', 'from', 'up', 'about', 'into', 'through', 'during',
            'before', 'after', 'above', 'below', 'between', 'among', 'within', 'without',
            'white', 'black', 'brown', 'red', 'green', 'blue', 'yellow', 'orange', 'purple',
            'small', 'large', 'big', 'little', 'tall', 'short', 'long', 'wide', 'narrow',
            'hot', 'cold', 'warm', 'cool', 'fresh', 'old', 'new', 'clean', 'dirty'
        }
        
        # 核心食物关键词（只保留最明确的食物词汇）
        core_food_keywords = {
            'bread', 'milk', 'toast', 'cheese', 'butter', 'egg', 'meat',
            'chicken', 'beef', 'pork', 'fish', 'rice', 'noodle', 'pasta',
            'vegetable', 'fruit', 'apple', 'banana', 'orange', 'tomato',
            'potato', 'carrot', 'onion', 'garlic', 'soup', 'salad',
            'sandwich', 'burger', 'pizza', 'cake', 'cookie', 'chocolate',
            'coffee', 'tea', 'juice', 'water', 'wine', 'beer',
            'cereal', 'oats', 'yogurt', 'cream', 'jam', 'honey', 'sugar',
            '面包', '牛奶', '鸡蛋', '米饭', '面条', '苹果', '香蕉', '西红柿', '土豆',
            '胡萝卜', '洋葱', '沙拉', '汤', '蛋糕', '饼干', '巧克力', '咖啡', '茶',
            '吐司', '酸奶', '果酱', '蜂蜜'
        }
        
        valid_foods = []
        seen_foods = set()  # 用于去重
        
        for food_name in food_names:
            food_lower = food_name.lower().strip()
            
            # 跳过空字符串或太短的词
            if not food_lower or len(food_lower) < 3:
                continue
                
            # 跳过明确的非食物词汇
            if food_lower in non_food_words:
                continue
                
            # 跳过完全匹配非食物词汇的情况（避免误过滤包含单个字母的正常食物）
            # 只有当食物名称完全等于非食物词汇时才过滤
            # 对于包含关系，只过滤明显的非食物组合词
            skip_food = False
            for non_word in non_food_words:
                # 完全匹配的情况
                if food_lower == non_word:
                    skip_food = True
                    break
                # 对于长度大于2的非食物词汇，检查是否作为独立词汇出现
                elif len(non_word) > 2 and (
                    food_lower.startswith(non_word + ' ') or 
                    food_lower.endswith(' ' + non_word) or 
                    ' ' + non_word + ' ' in food_lower
                ):
                    skip_food = True
                    break
            
            if skip_food:
                continue
                
            # 只保留包含核心食物关键词的词汇
            is_valid_food = False
            for keyword in core_food_keywords:
                if keyword in food_lower:
                    is_valid_food = True
                    break
                    
            if is_valid_food and food_lower not in seen_foods:
                valid_foods.append(food_name)
                seen_foods.add(food_lower)
        
        # 如果没有找到任何有效食物，返回空列表而不是猜测
        return valid_foods
    
    def _query_nutrition(self, food_name: str) -> Dict[str, Any]:
        """查询单个食物的营养信息"""
        # 首先尝试精确匹配
        nutrition = self.db.query(NutritionDatabase).filter(
            NutritionDatabase.food_name == food_name
        ).first()
        
        if nutrition:
            return self._format_nutrition_data(nutrition)
        
        # 如果精确匹配失败，使用模糊匹配
        all_foods = self.db.query(NutritionDatabase).all()
        best_match = None
        best_score = 0
        
        for food in all_foods:
            # 计算相似度
            score = fuzz.partial_ratio(food_name.lower(), food.food_name.lower())
            
            # 也检查别名
            if food.aliases:
                # 别名是用|分隔的字符串，需要分割
                aliases_list = food.aliases.split('|') if isinstance(food.aliases, str) else food.aliases
                for alias in aliases_list:
                    alias_score = fuzz.partial_ratio(food_name.lower(), alias.strip().lower())
                    score = max(score, alias_score)
            
            if score > best_score and score > 60:  # 降低相似度阈值，提高匹配率
                best_score = score
                best_match = food
        
        if best_match:
            result = self._format_nutrition_data(best_match)
            result["match_score"] = best_score
            result["matched_name"] = best_match.food_name
            return result
        
        # 如果都没找到，返回默认值
        return {
            "food_name": food_name,
            "calories": 0,
            "protein": 0,
            "fat": 0,
            "carbohydrate": 0,
            "fiber": 0,
            "match_score": 0,
            "matched_name": None,
            "status": "not_found"
        }
    
    def _format_nutrition_data(self, nutrition: NutritionDatabase) -> Dict[str, Any]:
        """格式化营养数据"""
        return {
            "id": nutrition.id,
            "food_name": nutrition.food_name,
            "category": nutrition.category,
            "calories": nutrition.calories,
            "protein": nutrition.protein,
            "fat": nutrition.fat,
            "carbohydrate": nutrition.carbohydrates,
            "fiber": nutrition.fiber,
            "sugar": nutrition.sugar,
            "vitamin_a": nutrition.vitamin_a,
            "vitamin_c": nutrition.vitamin_c,
            "calcium": nutrition.calcium,
            "iron": nutrition.iron,
            "status": "found"
        }