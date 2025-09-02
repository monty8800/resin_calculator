#!/usr/bin/env python3
"""
API测试脚本 - 验证树脂计算器API端点功能
"""
import requests
import json
import sys

BASE_URL = "http://localhost:8001/api"

def test_api_endpoint(endpoint, method="GET", data=None, description=""):
    """测试API端点"""
    url = f"{BASE_URL}{endpoint}"
    print(f"\n{'='*60}")
    print(f"测试: {description}")
    print(f"URL: {method} {url}")
    
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            try:
                result = response.json()
                print("响应数据:")
                print(json.dumps(result, indent=2, ensure_ascii=False))
                return True
            except json.JSONDecodeError:
                print("响应不是有效的JSON格式")
                print(f"响应内容: {response.text[:200]}...")
        else:
            print(f"请求失败: {response.text[:200]}...")
        
        return False
        
    except requests.exceptions.ConnectionError:
        print("❌ 连接失败 - 请确保开发服务器正在运行")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False

def main():
    """主测试函数"""
    print("🧪 开始测试树脂计算器API端点...")
    
    # 测试用例
    test_cases = [
        {
            "endpoint": "/resin-types/",
            "method": "GET",
            "description": "获取树脂类型列表"
        },
        {
            "endpoint": "/templates/",
            "method": "GET", 
            "description": "获取项目模板列表"
        },
        {
            "endpoint": "/calculations/",
            "method": "GET",
            "description": "获取计算历史记录"
        },
        {
            "endpoint": "/calculations/calculate/",
            "method": "POST",
            "data": {
                "length": 10.0,
                "width": 5.0,
                "height": 2.0,
                "unit_system": "metric",
                "project_name": "API测试项目"
            },
            "description": "执行体积计算"
        },
        {
            "endpoint": "/feedback/",
            "method": "GET",
            "description": "获取用户反馈列表"
        }
    ]
    
    success_count = 0
    total_count = len(test_cases)
    
    for test_case in test_cases:
        success = test_api_endpoint(
            endpoint=test_case["endpoint"],
            method=test_case["method"],
            data=test_case.get("data"),
            description=test_case["description"]
        )
        if success:
            success_count += 1
    
    print(f"\n{'='*60}")
    print(f"📊 测试结果: {success_count}/{total_count} 个端点测试成功")
    
    if success_count == total_count:
        print("✅ 所有API端点测试通过!")
    else:
        print("⚠️  部分API端点测试失败，请检查服务器状态和配置")
    
    # 测试API文档页面
    print(f"\n📚 API文档页面:")
    print(f"Swagger UI: http://localhost:8001/api/docs/")
    print(f"OpenAPI Schema: http://localhost:8001/api/schema/")

if __name__ == "__main__":
    main()
