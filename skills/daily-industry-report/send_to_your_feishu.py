#!/usr/bin/env python3
"""
发送行业报告到指定飞书地址
"""

import sys
import os
import subprocess
import requests
from datetime import datetime

# 你的飞书Webhook地址
FEISHU_WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/0b263d0e-90fd-41f2-be9c-b01b1199fe90"

def generate_report():
    """生成行业报告"""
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

def send_to_feishu(content):
    """发送到飞书"""
    try:
        # 提取标题和内容
        lines = content.strip().split('\n')
        title = lines[0] if lines else "行业报告"
        
        # 飞书卡片消息格式
        message = {
            "msg_type": "interactive",
            "card": {
                "config": {
                    "wide_screen_mode": True
                },
                "header": {
                    "title": {
                        "tag": "plain_text",
                        "content": title
                    },
                    "template": "blue"
                },
                "elements": [
                    {
                        "tag": "div",
                        "text": {
                            "tag": "plain_text",
                            "content": content[:2000]  # 限制长度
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
                                "content": f"📅 发送时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                            }
                        ]
                    }
                ]
            }
        }
        
        # 发送请求
        response = requests.post(
            FEISHU_WEBHOOK_URL,
            json=message,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get("code") == 0:
                print("✅ 行业报告已成功发送到飞书")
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

def main():
    """主函数"""
    print("📈 开始生成行业报告...")
    
    # 生成报告
    report_content = generate_report()
    print("✅ 报告生成完成")
    
    # 发送到飞书
    print("📤 正在发送到飞书...")
    if send_to_feishu(report_content):
        print("🎉 所有操作完成！请检查飞书是否收到报告")
    else:
        print("⚠️  发送失败，请检查配置")

if __name__ == "__main__":
    main()