#!/usr/bin/env python3
"""
飞书集成模块
将每日行业报告发送到飞书
"""

import os
import json
import requests
from datetime import datetime
from typing import Optional, Dict, Any

class FeishuNotifier:
    """飞书通知器"""
    
    def __init__(self, webhook_url: str = None):
        """
        初始化飞书通知器
        
        Args:
            webhook_url: 飞书机器人Webhook地址
                       格式: https://open.feishu.cn/open-apis/bot/v2/hook/xxxxxxxx
        """
        self.webhook_url = webhook_url or os.getenv("FEISHU_WEBHOOK_URL")
        self.enabled = bool(self.webhook_url)
        
        if not self.enabled:
            print("⚠️  飞书Webhook未配置，请设置FEISHU_WEBHOOK_URL环境变量")
            print("   或运行: export FEISHU_WEBHOOK_URL='你的webhook地址'")
    
    def send_text(self, title: str, content: str) -> bool:
        """发送文本消息到飞书"""
        if not self.enabled:
            print("❌ 飞书通知未启用")
            return False
        
        try:
            # 飞书消息格式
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
                        "template": "blue"  # blue, wathet, turquoise, green, yellow, orange, red, violet, purple, indigo, grey
                    },
                    "elements": [
                        {
                            "tag": "div",
                            "text": {
                                "tag": "lark_md",
                                "content": content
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
                                    "content": f"📅 报告时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
                                }
                            ]
                        }
                    ]
                }
            }
            
            response = requests.post(
                self.webhook_url,
                headers={"Content-Type": "application/json"},
                data=json.dumps(message),
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get("code") == 0:
                    print(f"✅ 飞书消息发送成功: {title}")
                    return True
                else:
                    print(f"❌ 飞书API返回错误: {result}")
            else:
                print(f"❌ 飞书请求失败: {response.status_code}")
                
        except Exception as e:
            print(f"❌ 发送飞书消息失败: {e}")
        
        return False
    
    def send_daily_report(self, report_content: str) -> bool:
        """发送每日行业报告到飞书"""
        current_date = datetime.now().strftime("%Y年%m月%d日")
        title = f"📈 {current_date} 6大核心赛道日报"
        
        # 简化报告内容，适合飞书显示
        lines = report_content.split('\n')
        simplified_content = ""
        
        # 提取关键信息
        key_sections = []
        current_section = []
        
        for line in lines:
            if line.startswith("🚀 今日板块表现对比:") or \
               line.startswith("🎯 投资建议:") or \
               line.startswith("🔮 明日展望:"):
                if current_section:
                    key_sections.append("\n".join(current_section))
                    current_section = []
            current_section.append(line)
        
        if current_section:
            key_sections.append("\n".join(current_section))
        
        simplified_content = "\n\n".join(key_sections[:3])  # 取前3个关键部分
        
        return self.send_text(title, simplified_content)
    
    def send_full_report(self, report_content: str) -> bool:
        """发送完整报告到飞书（分部分发送）"""
        current_date = datetime.now().strftime("%Y年%m月%d日")
        
        # 分割报告为多个部分
        sections = report_content.split('\n\n')
        
        success = True
        
        # 第一部分：标题和板块表现
        if sections:
            title1 = f"📊 {current_date} 板块表现"
            content1 = sections[0] + "\n\n" + (sections[1] if len(sections) > 1 else "")
            success &= self.send_text(title1, content1)
        
        # 第二部分：投资建议
        if len(sections) > 2:
            title2 = f"🎯 {current_date} 投资建议"
            content2 = sections[2] + "\n\n" + (sections[3] if len(sections) > 3 else "")
            success &= self.send_text(title2, content2)
        
        return success

def test_feishu_connection(webhook_url: str = None):
    """测试飞书连接"""
    notifier = FeishuNotifier(webhook_url)
    
    if not notifier.enabled:
        print("请先配置飞书Webhook:")
        print("1. 在飞书中创建群聊")
        print("2. 添加'群机器人'")
        print("3. 获取Webhook地址")
        print("4. 设置环境变量: export FEISHU_WEBHOOK_URL='你的地址'")
        return False
    
    # 发送测试消息
    test_title = "🧪 飞书连接测试"
    test_content = "这是一条测试消息，用于验证飞书机器人连接是否正常。\n\n✅ 如果收到此消息，说明配置成功！"
    
    print("正在发送测试消息到飞书...")
    success = notifier.send_text(test_title, test_content)
    
    if success:
        print("✅ 飞书连接测试成功！")
        print("   请检查飞书是否收到测试消息")
    else:
        print("❌ 飞书连接测试失败")
        print("   请检查:")
        print("   1. Webhook地址是否正确")
        print("   2. 网络连接是否正常")
        print("   3. 飞书机器人是否已启用")
    
    return success

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        webhook_url = sys.argv[2] if len(sys.argv) > 2 else None
        test_feishu_connection(webhook_url)
    else:
        print("飞书集成模块")
        print("=" * 40)
        print("使用方法:")
        print("  1. 测试连接: python3 feishu_integration.py test [webhook_url]")
        print("  2. 发送消息:")
        print("     from feishu_integration import FeishuNotifier")
        print("     notifier = FeishuNotifier('你的webhook地址')")
        print("     notifier.send_text('标题', '内容')")
        print("")
        print("配置步骤:")
        print("  1. 在飞书创建群聊")
        print("  2. 添加'群机器人' -> '自定义机器人'")
        print("  3. 设置机器人名称和描述")
        print("  4. 复制Webhook地址")
        print("  5. 设置环境变量: export FEISHU_WEBHOOK_URL='地址'")