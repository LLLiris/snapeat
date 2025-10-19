#!/usr/bin/env python3
"""
营养数据验证脚本
验证CSV文件中营养数据的完整性和准确性
"""
import os
import pandas as pd

def validate_nutrition_data():
    """验证营养数据"""
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "nutrition_db.csv")
    
    if not os.path.exists(csv_path):
        print(f"CSV文件不存在: {csv_path}")
        return False
    
    print(f"正在验证营养数据文件: {csv_path}")
    
    try:
        # 读取CSV文件
        df = pd.read_csv(csv_path, encoding='utf-8')
        print(f"成功读取CSV文件，共 {len(df)} 条记录")
        
        # 验证必需字段
        required_fields = ['food_name', 'food_name_en', 'category', 'calories', 'protein', 'fat', 'carbohydrate']
        missing_fields = [field for field in required_fields if field not in df.columns]
        
        if missing_fields:
            print(f"缺少必需字段: {missing_fields}")
            return False
        
        print("✓ 所有必需字段都存在")
        
        # 验证数据完整性
        for field in required_fields:
            null_count = df[field].isnull().sum()
            if null_count > 0:
                print(f"警告: {field} 字段有 {null_count} 个空值")
        
        # 验证营养数据的合理性
        print("\n营养数据合理性检查:")
        
        # 检查热量范围 (0-1000 kcal/100g)
        invalid_calories = df[(df['calories'] < 0) | (df['calories'] > 1000)]
        if not invalid_calories.empty:
            print(f"警告: 发现 {len(invalid_calories)} 个异常热量值")
            for _, row in invalid_calories.iterrows():
                print(f"  - {row['food_name']}: {row['calories']} kcal")
        else:
            print("✓ 热量数据合理")
        
        # 检查蛋白质范围 (0-100g/100g)
        invalid_protein = df[(df['protein'] < 0) | (df['protein'] > 100)]
        if not invalid_protein.empty:
            print(f"警告: 发现 {len(invalid_protein)} 个异常蛋白质值")
        else:
            print("✓ 蛋白质数据合理")
        
        # 检查脂肪范围 (0-100g/100g)
        invalid_fat = df[(df['fat'] < 0) | (df['fat'] > 100)]
        if not invalid_fat.empty:
            print(f"警告: 发现 {len(invalid_fat)} 个异常脂肪值")
        else:
            print("✓ 脂肪数据合理")
        
        # 检查碳水化合物范围 (0-100g/100g)
        invalid_carbs = df[(df['carbohydrate'] < 0) | (df['carbohydrate'] > 100)]
        if not invalid_carbs.empty:
            print(f"警告: 发现 {len(invalid_carbs)} 个异常碳水化合物值")
        else:
            print("✓ 碳水化合物数据合理")
        
        # 统计食物分类
        print(f"\n食物分类统计:")
        category_counts = df['category'].value_counts()
        for category, count in category_counts.items():
            print(f"  - {category}: {count} 种")
        
        # 显示营养密度最高的食物
        print(f"\n营养密度分析:")
        
        # 蛋白质含量最高的食物
        high_protein = df.nlargest(3, 'protein')[['food_name', 'protein']]
        print("蛋白质含量最高的食物:")
        for _, row in high_protein.iterrows():
            print(f"  - {row['food_name']}: {row['protein']}g")
        
        # 维生素C含量最高的食物
        if 'vitamin_c' in df.columns:
            high_vitamin_c = df.nlargest(3, 'vitamin_c')[['food_name', 'vitamin_c']]
            print("维生素C含量最高的食物:")
            for _, row in high_vitamin_c.iterrows():
                print(f"  - {row['food_name']}: {row['vitamin_c']}mg")
        
        # 检查别名格式
        print(f"\n别名格式检查:")
        if 'aliases' in df.columns:
            alias_issues = 0
            for _, row in df.iterrows():
                if pd.notna(row['aliases']):
                    aliases = row['aliases'].split('|')
                    if len(aliases) < 2:
                        alias_issues += 1
            
            if alias_issues > 0:
                print(f"警告: {alias_issues} 个食物的别名数量较少")
            else:
                print("✓ 别名格式正常")
        
        print(f"\n✓ 营养数据验证完成！")
        print(f"总计: {len(df)} 种食物，涵盖 {len(category_counts)} 个分类")
        
        return True
        
    except Exception as e:
        print(f"验证过程中发生错误: {e}")
        return False

if __name__ == "__main__":
    print("开始验证营养数据...")
    success = validate_nutrition_data()
    if success:
        print("验证成功！营养数据质量良好。")
    else:
        print("验证失败！请检查数据文件。")