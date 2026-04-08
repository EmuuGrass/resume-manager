#!/usr/bin/env python3
"""
发送盘中板块排行到飞书
"""

import subprocess
import requests
import json
import os
import time
import sys
from datetime import datetime

# 添加技能目录到路径
sys.path.insert(0, '/home/admin/clawd/skills/stock-sectors')

# 飞书Webhook地址
FEISHU_WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/0b263d0e-90fd-41f2-be9c-b01b1199fe90"

def get_sectors_data():
    """获取实时板块数据"""
    try:
        from stock_sectors import StockSectorsSkill
        
        skill = StockSectorsSkill()
        sectors = skill.get_sectors_data(force_refresh=True)
        
        if not sectors:
            return None, None, None
        
        # 分类板块
        up_sectors = [s for s in sectors if s["change"] > 0]
        down_sectors = [s for s in sectors if s["change"] < 0]
        flat_sectors = [s for s in sectors if s["change"] == 0]
        
        # 统计
        up_count = len(up_sectors)
        down_count = len(down_sectors)
        flat_count = len(flat_sectors)
        avg_change = sum(s["change"] for s in sectors) / len(sectors) if sectors else 0
        
        # 上涨前三（按涨幅降序）
        up_sectors.sort(key=lambda x: x["change"], reverse=True)
        up_top3 = up_sectors[:3] if up_sectors else []
        
        # 下跌前三（按跌幅升序，最负的在前面）
        down_sectors.sort(key=lambda x: x["change"])
        down_top3 = down_sectors[:3] if down_sectors else []
        
        stats = {
            "up": up_count,
            "down": down_count,
            "flat": flat_count,
            "avg_change": avg_change
        }
        
        return stats, up_top3, down_top3
        
    except Exception as e:
        print(f"❌ 获取数据失败: {e}")
        return None, None, None

def send_to_feishu(stats, up_top3, down_top3, title="📊 盘中板块排行"):
    """发送到飞书"""
    try:
        # 获取当前时间
        current_time = datetime.now().strftime('%H:%M')
        
        # 添加时间说明
        time_note = ""
        hour = datetime.now().hour
        if hour == 10:
            time_note = "（早盘）"
        elif hour == 14:
            time_note = "（午盘）"
        
        full_title = f"{title}{time_note}"
        
        # 构建上涨前三文本
        up_text = []
        for i, s in enumerate(up_top3, 1):
            emoji = "🔥🔥" if s["change"] > 3 else "🔥" if s["change"] > 1 else "📈"
            up_text.append(f"{i}. {s['name']} {emoji} {s['change']:+.2f}%")
        
        # 构建下跌前三文本
        down_text = []
        if down_top3:
            for i, s in enumerate(down_top3, 1):
                emoji = "📉📉" if s["change"] < -3 else "📉" if s["change"] < -1 else ""
                down_text.append(f"{i}. {s['name']} {emoji} {s['change']:+.2f}%")
        else:
            down_text.append("✅ 今日无下跌板块")
        
        # 市场概况
        avg_emoji = "📈" if stats["avg_change"] > 0 else "📉" if stats["avg_change"] < 0 else "➡️"
        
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
                        "content": full_title
                    },
                    "template": "blue"
                },
                "elements": [
                    {
                        "tag": "div",
                        "text": {
                            "tag": "lark_md",
                            "content": f"**📈 市场概况**\n上涨{stats['up']}个 | 下跌{stats['down']}个 | 平盘{stats['flat']}个\n平均涨跌: {avg_emoji} {stats['avg_change']:+.2f}%"
                        }
                    },
                    {
                        "tag": "hr"
                    },
                    {
                        "tag": "div",
                        "text": {
                            "tag": "lark_md",
                            "content": f"**🚀 上涨前三**\n" + "\n".join(up_text)
                        }
                    },
                    {
                        "tag": "hr"
                    },
                    {
                        "tag": "div",
                        "text": {
                            "tag": "lark_md",
                            "content": f"**📉 下跌前三**\n" + "\n".join(down_text)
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
                                "content": f"⏰ {current_time} | 数据来源：东方财富"
                            }
                        ]
                    }
                ]
            }
        }
        
        # 发送请求 - 添加重试机制
        max_retries = 2
        for attempt in range(max_retries):
            try:
                response = requests.post(FEISHU_WEBHOOK_URL, json=message, timeout=10)
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("code") == 0:
                        print(f"✅ {full_title}发送成功")
                        return True
                    else:
                        error_msg = result.get("msg", "未知错误")
                        print(f"❌ 飞书返回错误 (尝试 {attempt+1}/{max_retries}): {error_msg}")
                        
                        # 如果是频率限制，等待后重试
                        if "frequency limited" in str(error_msg).lower():
                            if attempt < max_retries - 1:
                                wait_time = 30
                                print(f"⏳ 频率限制，等待{wait_time}秒后重试...")
                                time.sleep(wait_time)
                                continue
                        return False
                else:
                    print(f"❌ HTTP错误 {response.status_code} (尝试 {attempt+1}/{max_retries})")
                    if attempt < max_retries - 1:
                        time.sleep(10)
                        continue
                    return False
                    
            except requests.exceptions.Timeout:
                print(f"❌ 请求超时 (尝试 {attempt+1}/{max_retries})")
                if attempt < max_retries - 1:
                    time.sleep(10)
                    continue
                return False
            except Exception as e:
                print(f"❌ 请求异常: {str(e)} (尝试 {attempt+1}/{max_retries})")
                if attempt < max_retries - 1:
                    time.sleep(10)
                    continue
                return False
                
        return False
            
    except Exception as e:
        print(f"❌ 发送失败: {str(e)}")
        return False

def main():
    """主函数"""
    print("📊 开始获取实时板块数据...")
    
    # 获取实时数据
    stats, up_top3, down_top3 = get_sectors_data()
    
    if not stats:
        print("❌ 无法获取数据，请检查网络连接")
        return False
    
    print(f"📈 获取数据成功：上涨{stats['up']}个，下跌{stats['down']}个，平盘{stats['flat']}个，平均涨跌{stats['avg_change']:+.2f}%")
    if up_top3:
        print(f"🚀 领涨板块：{up_top3[0]['name']} +{up_top3[0]['change']:.2f}%")
    if down_top3:
        print(f"📉 领跌板块：{down_top3[0]['name']} {down_top3[0]['change']:.2f}%")
    
    # 发送到飞书
    if send_to_feishu(stats, up_top3, down_top3):
        print("🎉 任务完成！请检查飞书")
        return True
    else:
        print("❌ 任务失败")
        return False

if __name__ == "__main__":
    main()