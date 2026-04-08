#!/usr/bin/env python3
"""
发送市场综合报告到飞书
包含：1. 每日行业报告 2. A股板块排行
"""

import subprocess
import requests
import json
import os
from datetime import datetime

# 飞书Webhook地址
FEISHU_WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/0b263d0e-90fd-41f2-be9c-b01b1199fe90"

def generate_industry_report():
    """生成每日行业报告"""
    try:
        skill_dir = "/home/admin/clawd/skills/daily-industry-report"
        result = subprocess.run(
            ["python3", "daily_report.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            cwd=skill_dir
        )
        return result.stdout.strip()
    except Exception as e:
        return f"生成行业报告失败: {str(e)}"

def generate_sectors_report():
    """生成板块排行报告"""
    try:
        skill_dir = "/home/admin/clawd/skills/stock-sectors"
        result = subprocess.run(
            ["python3", "stock_sectors.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            cwd=skill_dir
        )
        return result.stdout.strip()
    except Exception as e:
        return f"生成板块排行失败: {str(e)}"

def create_combined_report():
    """创建综合报告"""
    print("📊 开始生成综合市场报告...")
    
    # 生成两份报告
    industry_report = generate_industry_report()
    sectors_report = generate_sectors_report()
    
    # 组合报告
    combined = f"""📈 市场综合报告
{datetime.now().strftime('%Y-%m-%d %H:%M')}
────────────────────────────

🎯 第一部分：核心赛道分析
────────────────────────────
{industry_report[:800]}

────────────────────────────
📊 第二部分：板块实时排行  
────────────────────────────
{sectors_report[:800]}

────────────────────────────
💡 数据说明
────────────────────────────
• 行业报告：6大核心赛道深度分析
• 板块排行：A股实时板块涨跌排行
• 更新时间：{datetime.now().strftime('%H:%M')}
• 投资有风险，数据仅供参考"""
    
    return combined

def send_to_feishu(content, title="📈 市场综合报告"):
    """发送到飞书"""
    try:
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
                        "content": title
                    },
                    "template": "wathet"
                },
                "elements": [
                    {
                        "tag": "markdown",
                        "content": content[:1800]
                    },
                    {
                        "tag": "hr"
                    },
                    {
                        "tag": "note",
                        "elements": [
                            {
                                "tag": "plain_text",
                                "content": f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M')} | 市场综合报告"
                            }
                        ]
                    }
                ]
            }
        }
        
        # 发送请求
        response = requests.post(FEISHU_WEBHOOK_URL, json=message, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            if result.get("code") == 0:
                print("✅ 综合报告发送成功")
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

def send_separate_reports():
    """分别发送两份报告"""
    print("📤 开始发送单独报告...")
    
    # 发送行业报告
    print("1. 发送行业报告...")
    industry_report = generate_industry_report()
    send_to_feishu(industry_report[:1500], "📈 每日行业报告")
    
    # 发送板块排行
    print("2. 发送板块排行...")
    sectors_report = generate_sectors_report()
    send_to_feishu(sectors_report[:1500], "📊 A股板块排行")
    
    print("✅ 两份报告发送完成")

def main():
    """主函数"""
    print("🚀 开始市场报告发送任务")
    print("=" * 50)
    
    # 选项1：发送综合报告
    # combined = create_combined_report()
    # send_to_feishu(combined)
    
    # 选项2：发送两份单独报告（更清晰）
    send_separate_reports()
    
    print("=" * 50)
    print("🎉 任务完成！请检查飞书")

if __name__ == "__main__":
    main()