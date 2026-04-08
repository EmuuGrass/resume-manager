#!/usr/bin/env python3
"""
调试飞书发送问题
"""

import requests
import json
from datetime import datetime

FEISHU_WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/0b263d0e-90fd-41f2-be9c-b01b1199fe90"

def test_simple_message():
    """发送简单的测试消息"""
    print("🧪 发送简单测试消息...")
    
    # 简单的文本消息
    message = {
        "msg_type": "text",
        "content": {
            "text": "🧪 飞书连接测试 - " + datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    }
    
    try:
        response = requests.post(FEISHU_WEBHOOK_URL, json=message, timeout=10)
        print(f"📊 响应状态码: {response.status_code}")
        print(f"📊 响应内容: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"📊 JSON响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
            return True
        return False
        
    except Exception as e:
        print(f"❌ 请求异常: {str(e)}")
        return False

def test_card_message():
    """发送卡片消息测试"""
    print("\n🎴 发送卡片消息测试...")
    
    message = {
        "msg_type": "interactive",
        "card": {
            "config": {
                "wide_screen_mode": True
            },
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": "📈 测试卡片消息"
                },
                "template": "blue"
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "tag": "plain_text",
                        "content": "这是一条测试消息，用于验证飞书机器人是否正常工作。"
                    }
                },
                {
                    "tag": "note",
                    "elements": [
                        {
                            "tag": "plain_text",
                            "content": f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                        }
                    ]
                }
            ]
        }
    }
    
    try:
        response = requests.post(FEISHU_WEBHOOK_URL, json=message, timeout=10)
        print(f"📊 响应状态码: {response.status_code}")
        print(f"📊 响应内容: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"📊 JSON响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
            return True
        return False
        
    except Exception as e:
        print(f"❌ 请求异常: {str(e)}")
        return False

def main():
    print("🔍 开始调试飞书发送问题...")
    print(f"📝 Webhook地址: {FEISHU_WEBHOOK_URL}")
    print("=" * 50)
    
    # 测试1: 简单文本消息
    if test_simple_message():
        print("\n✅ 简单文本消息发送成功")
    else:
        print("\n❌ 简单文本消息发送失败")
    
    # 测试2: 卡片消息
    if test_card_message():
        print("\n✅ 卡片消息发送成功")
    else:
        print("\n❌ 卡片消息发送失败")
    
    print("\n🔧 建议检查:")
    print("1. 飞书机器人是否已添加到群聊")
    print("2. 机器人是否被禁用")
    print("3. Webhook地址是否正确")
    print("4. 网络连接是否正常")

if __name__ == "__main__":
    main()