#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试AI API响应内容的编码
"""
import asyncio
import json
from app.services.volcengine_api import VolcengineAPI
from app.services.ai_agents import AnalysisContext, HealthGoalAgent

async def test_ai_response():
    """测试AI API的响应内容"""
    print("开始测试AI API响应...")
    
    # 创建测试上下文
    context = AnalysisContext()
    context.health_goal = "减脂"
    context.identified_foods = ["牛奶", "面包"]
    context.total_nutrition = {
        'calories_100g': 117.0,
        'protein_100g': 6.4,
        'fat_100g': 2.0,
        'carbohydrate_100g': 19.0
    }
    
    # 创建API客户端和代理
    api_client = VolcengineAPI()
    health_agent = HealthGoalAgent(api_client)
    
    print("测试流式响应...")
    try:
        async for chunk in health_agent.analyze_stream(context):
            print(f"收到数据块: {repr(chunk)}")
            
            # 尝试解析JSON
            if chunk.startswith("data: "):
                data_str = chunk[6:]
                try:
                    data = json.loads(data_str)
                    if 'content' in data:
                        content = data['content']
                        print(f"解析的内容: {repr(content)}")
                        print(f"内容类型: {type(content)}")
                        print(f"内容编码: {content.encode('utf-8') if isinstance(content, str) else 'N/A'}")
                        print(f"显示内容: {content}")
                        print("-" * 50)
                except json.JSONDecodeError as e:
                    print(f"JSON解析失败: {e}")
                    print(f"原始数据: {repr(data_str)}")
            
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await api_client.close()

if __name__ == "__main__":
    asyncio.run(test_ai_response())