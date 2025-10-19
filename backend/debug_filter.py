#!/usr/bin/env python3
# -*- coding: utf-8 -*-

def test_filter_logic():
    """测试食物过滤逻辑"""
    
    # 复制过滤方法中的逻辑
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
    
    # 测试食物列表
    food_names = ['bread', 'milk']
    
    print("=== 食物过滤测试 ===")
    print(f"输入食物: {food_names}")
    
    valid_foods = []
    seen_foods = set()
    
    for food_name in food_names:
        food_lower = food_name.lower().strip()
        print(f"\n处理食物: '{food_name}' -> '{food_lower}'")
        
        # 检查长度
        if not food_lower or len(food_lower) < 3:
            print(f"  ❌ 跳过: 长度不足 (长度: {len(food_lower)})")
            continue
        else:
            print(f"  ✅ 长度检查通过 (长度: {len(food_lower)})")
            
        # 检查是否为非食物词汇
        if food_lower in non_food_words:
            print(f"  ❌ 跳过: 在非食物词汇列表中")
            continue
        else:
            print(f"  ✅ 不在非食物词汇列表中")
            
        # 检查是否应该跳过（使用修复后的逻辑）
        skip_food = False
        for non_word in non_food_words:
            # 完全匹配的情况
            if food_lower == non_word:
                print(f"  ❌ 跳过: 完全匹配非食物词汇 '{non_word}'")
                skip_food = True
                break
            # 对于长度大于2的非食物词汇，检查是否作为独立词汇出现
            elif len(non_word) > 2 and (
                food_lower.startswith(non_word + ' ') or 
                food_lower.endswith(' ' + non_word) or 
                ' ' + non_word + ' ' in food_lower
            ):
                print(f"  ❌ 跳过: 包含独立非食物词汇 '{non_word}'")
                skip_food = True
                break
        
        if skip_food:
            continue
        else:
            print(f"  ✅ 通过非食物词汇检查")
            
        # 检查是否包含核心食物关键词
        is_valid_food = False
        matched_keywords = []
        for keyword in core_food_keywords:
            if keyword in food_lower:
                is_valid_food = True
                matched_keywords.append(keyword)
                
        if is_valid_food:
            print(f"  ✅ 包含核心食物关键词: {matched_keywords}")
        else:
            print(f"  ❌ 不包含任何核心食物关键词")
            continue
            
        # 检查去重
        if food_lower not in seen_foods:
            print(f"  ✅ 未重复，添加到结果")
            valid_foods.append(food_name)
            seen_foods.add(food_lower)
        else:
            print(f"  ❌ 已存在，跳过重复")
    
    print(f"\n=== 最终结果 ===")
    print(f"有效食物: {valid_foods}")
    print(f"食物数量: {len(valid_foods)}")

if __name__ == "__main__":
    test_filter_logic()