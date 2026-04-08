#!/usr/bin/env python3
"""
测试华尔街见闻API
"""

import requests
import json
import logging

logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_api():
    API_URL = 'https://api.wallstreetcn.com/apiv1/content/articles'
    
    params = {
        'type': 'article',
        'order': '-created_at',
        'limit': 5
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'application/json',
        'Referer': 'https://wallstreetcn.com/'
    }
    
    try:
        print("发送请求...")
        response = requests.get(API_URL, params=params, headers=headers, timeout=10)
        
        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        print(f"响应内容类型: {response.headers.get('content-type')}")
        print(f"响应长度: {len(response.text)}")
        
        # 查看前500个字符
        print(f"\n响应前500字符:")
        print(response.text[:500])
        
        # 尝试解析JSON
        try:
            data = response.json()
            print(f"\nJSON解析成功，类型: {type(data)}")
            
            if isinstance(data, dict):
                print(f"字典键: {list(data.keys())}")
                print(f"code: {data.get('code')}")
                print(f"message: {data.get('message')}")
                
                if 'data' in data:
                    data_part = data['data']
                    print(f"data类型: {type(data_part)}")
                    if isinstance(data_part, dict):
                        print(f"data键: {list(data_part.keys())}")
                        if 'items' in data_part:
                            items = data_part['items']
                            print(f"items类型: {type(items)}, 长度: {len(items) if isinstance(items, list) else 'N/A'}")
                            
                            # 显示第一条新闻
                            if isinstance(items, list) and len(items) > 0:
                                first_item = items[0]
                                print(f"\n第一条新闻:")
                                print(f"  标题: {first_item.get('title', 'N/A')[:50]}...")
                                print(f"  作者: {first_item.get('author', {}).get('display_name', 'N/A')}")
                                print(f"  摘要: {first_item.get('content_short', 'N/A')[:100]}...")
            elif isinstance(data, str):
                print(f"响应是字符串，尝试重新解析...")
                try:
                    data = json.loads(data)
                    print(f"重新解析成功，类型: {type(data)}")
                except json.JSONDecodeError as e:
                    print(f"重新解析失败: {e}")
                    
        except json.JSONDecodeError as e:
            print(f"JSON解析失败: {e}")
            print(f"响应内容: {response.text[:200]}")
            
    except Exception as e:
        print(f"请求失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_api()