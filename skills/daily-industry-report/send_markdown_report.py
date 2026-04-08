#!/usr/bin/env python3
"""
使用markdown格式发送行业报告到飞书
"""

import subprocess
import requests
import json
from datetime import datetime
import os

FEISHU_WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/0b263d0e-90fd-41f2-be9c-b01b1199fe90"

def generate_report():
    """生成报告"""
    try:
        result = subprocess.run(
            ["python3", "daily_report.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            cwd=os.path.dirname(__file__)
        )
        return result.stdout
    except Exception as e:
        return f"生成报告失败: {str(e)}"

def create_markdown_content(report):
    """创建markdown格式内容"""
    # 简化报告，移除过多的分隔线
    lines = report.split('\n')
    md_lines = []
    
    for line in lines:
        # 移除过多的等号线
        if "===" in line or "---" in line:
            if len(md_lines) > 0 and "---" not in md_lines[-1]:
                md_lines.append("---")
        else:
            md_lines.append(line)
    
    # 限制长度
    md_content = '\n'.join(md_lines[:40])
    return md_content

def send_markdown_to_feishu():
    """发送markdown格式报告"""
    print("📝 生成markdown格式报告...")
    
    # 生成报告
    report = generate_report()
    md_content = create_markdown_content(report)
    
    # 飞书markdown消息
    message = {
        "msg_type": "interactive",
        "card": {
            "config": {
                "wide_screen_mode": True
            },
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": "📈 每日行业报告"
                },
                "template": "wathet"
            },
            "elements": [
                {
                    "tag": "markdown",
                    "content": md_content[:2000]
                },
                {
                    "tag": "hr"
                },
                {
                    "tag": "note",
                    "elements": [
                        {
                            "tag": "plain_text",
                            "content": f"报告时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
                        }
                    ]
                }
            ]
        }
    }
    
    try:
        print("📤 发送到飞书...")
        response = requests.post(FEISHU_WEBHOOK_URL, json=message, timeout=10)
        print(f"📊 响应状态码: {response.status_code}")
        print(f"📊 响应内容: {response.text[:200]}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get("code") == 0:
                print("✅ Markdown报告发送成功")
                return True
            else:
                print(f"❌ 飞书返回错误: {json.dumps(result, indent=2)}")
                return False
        else:
            print(f"❌ HTTP错误: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 发送失败: {str(e)}")
        return False

if __name__ == "__main__":
    send_markdown_to_feishu()