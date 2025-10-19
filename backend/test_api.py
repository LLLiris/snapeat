#!/usr/bin/env python3
"""
测试分析记录API
"""
import requests
import json

def test_history_api():
    # 测试获取历史记录API
    base_url = "http://localhost:8000/api/v1"
    
    # 从数据库中获取一个真实的session_id
    session_ids = [
        "935ca979-f756-449d-b725-f9b66699b948",
        "897d6d84-4ce0-4d74-a15f-30a6e2ea459c", 
        "cd1e1e34-12b6-40b7-ae42-8145f947897d"
    ]
    
    for session_id in session_ids:
        print(f"\n=== 测试Session ID: {session_id} ===")
        
        try:
            url = f"{base_url}/analysis/history/{session_id}"
            print(f"请求URL: {url}")
            
            response = requests.get(url, timeout=10)
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"返回数据:")
                print(f"  Session ID: {data.get('session_id')}")
                print(f"  总记录数: {data.get('total_count')}")
                print(f"  记录数量: {len(data.get('records', []))}")
                
                # 显示前3条记录的详细信息
                records = data.get('records', [])
                for i, record in enumerate(records[:3]):
                    print(f"  记录 {i+1}:")
                    print(f"    ID: {record.get('id')}")
                    print(f"    AI描述: {record.get('ai_description', '')[:50]}...")
                    print(f"    识别食物: {record.get('recognized_foods')}")
                    print(f"    总热量: {record.get('total_calories')}")
                    print(f"    创建时间: {record.get('created_at')}")
            else:
                print(f"请求失败: {response.text}")
                
        except Exception as e:
            print(f"请求异常: {e}")

def test_health_check():
    print("=== 测试健康检查API ===")
    try:
        url = "http://localhost:8000/api/v1/health/check"
        response = requests.get(url, timeout=5)
        print(f"健康检查状态码: {response.status_code}")
        if response.status_code == 200:
            print(f"健康检查响应: {response.json()}")
        else:
            print(f"健康检查失败: {response.text}")
    except Exception as e:
        print(f"健康检查异常: {e}")

if __name__ == "__main__":
    test_health_check()
    test_history_api()