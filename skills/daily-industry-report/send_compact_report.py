#!/usr/bin/env python3
"""
发送精简版行业报告到飞书
"""

import subprocess
import requests
import json
from datetime import datetime

FEISHU_WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/0b263d0e-90fd-41f2-be9c-b01b1199fe90"

def generate_compact_report():
    """生成精简版报告"""
    try:
        result = subprocess.run(
            ["python3", "daily_report.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            cwd=os.path.dirname(__file__)
        )
        full_report = result.stdout
        
        # 提取关键信息，制作精简版
        lines = full_report.split('\n')
        compact_lines = []
        
        for line in lines:
            if line.startswith("📈") or line.startswith("🚀") or line.startswith("🎯") or line.startswith("🔮"):
                compact_lines.append(line)
            elif "领涨:" in line:
                compact_lines.append(line)
            elif line.strip() and len(line.strip()) < 50:  # 短行
                compact_lines.append(line)
        
        # 只取前20行
        compact_report = '\n'.join(compact_lines[:20])
        return compact_report
        
    except Exception as e:
        return f"生成报告失败: {str(e)}"

def send_compact_to_feishu():
    """发送精简报告到飞书"""
    print("📈 生成精简版行业报告...")
    
    # 生成报告
    report = generate_compact_report()
    
    # 飞书卡片消息
    message = {
        "msg_type": "interactive",
        "card": {
            "config": {
                "wide_screen_mode": True
            },
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": "📈 行业报告（精简版）"
                },
                "template": "blue"
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "tag": "plain_text",
                        "content": report[:1000]  # 限制长度
                    }
                },
                {
                    "tag": "hr"
                },
                {
                    "tag": "note",
                    "elements": [
                        {
                            "tag": "plain_text",
                            "content": f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                        }
                    ]
                }
            ]
        }
    }
    
    try:
        response = requests.post(FEISHU_WEBHOOK_URL, json=message, timeout=10)
        print(f"📊 响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get("code") == 0:
                print("✅ 精简版报告发送成功")
                return True
            else:
                print(f"❌ 飞书返回错误: {result}")
                return False
        else:
            print(f"❌ HTTP错误: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 发送失败: {str(e)}")
        return False

if __name__ == "__main__":
    import os
    send_compact_to_feishu()