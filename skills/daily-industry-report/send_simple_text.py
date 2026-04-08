#!/usr/bin/env python3
"""
使用最简单的文本格式发送行业报告到飞书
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

def create_simple_text(report):
    """创建简化文本"""
    lines = report.split('\n')
    simple_lines = []
    
    # 只保留关键行
    for line in lines:
        if any(keyword in line for keyword in ["📈", "🚀", "🎯", "🔮", "💰", "📊", "⚠️", "领涨:", "重点关注:", "适度参与:"]):
            simple_lines.append(line)
        elif line.strip() and len(line.strip()) < 60:
            simple_lines.append(line)
    
    # 取前15行
    return '\n'.join(simple_lines[:15])

def send_simple_text_to_feishu():
    """发送简单文本到飞书"""
    print("📋 生成简单文本报告...")
    
    # 生成报告
    report = generate_report()
    simple_text = create_simple_text(report)
    
    # 添加标题和时间
    final_text = f"📈 行业报告摘要\n{datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n{simple_text}"
    
    # 飞书简单文本消息（最稳定）
    message = {
        "msg_type": "text",
        "content": {
            "text": final_text[:2000]  # 飞书文本消息限制
        }
    }
    
    try:
        print("📤 发送简单文本到飞书...")
        response = requests.post(FEISHU_WEBHOOK_URL, json=message, timeout=10)
        print(f"📊 响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get("code") == 0:
                print("✅ 简单文本报告发送成功")
                return True
            else:
                print(f"❌ 飞书返回错误: {json.dumps(result, indent=2)}")
                return False
        else:
            print(f"❌ HTTP错误: {response.status_code}")
            print(f"❌ 响应内容: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ 发送失败: {str(e)}")
        return False

if __name__ == "__main__":
    send_simple_text_to_feishu()