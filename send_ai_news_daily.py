#!/usr/bin/env python3
"""
AI业界新闻每日推送 - 发送到飞书
整理AI关键资讯源，方便跟进最新动态
"""

import requests
import json
import time
from datetime import datetime

# 飞书Webhook地址
FEISHU_WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/0b263d0e-90fd-41f2-be9c-b01b1199fe90"

def generate_daily_outline():
    """生成每日AI资讯大纲"""
    
    # AI资讯分类整理
    outline = {
        "🔥 今日关注": [
            {"name": "OpenAI 官方动态", "url": "https://openai.com/news", "desc": "GPT系列、API更新、新功能发布"},
            {"name": "Claude 更新日志", "url": "https://www.anthropic.com/news", "desc": "Anthropic最新功能和研究"},
            {"name": "Google AI Blog", "url": "https://ai.googleblog.com/", "desc": "DeepMind、Gemini、TPU进展"},
        ],
        "🤖 大模型动态": [
            {"name": "Hugging Face", "url": "https://huggingface.co/models", "desc": "开源模型发布和排行榜"},
            {"name": "ArXiv CS.AI", "url": "https://arxiv.org/list/cs.AI/recent", "desc": "最新AI研究论文"},
            {"name": "Papers with Code", "url": "https://paperswithcode.com/", "desc": "SOTA模型和Benchmark"},
            {"name": "LMSYS Chatbot Arena", "url": "https://chat.lmsys.org/", "desc": "大模型对战排行榜"},
        ],
        "🏢 科技巨头": [
            {"name": "Microsoft AI", "url": "https://news.microsoft.com/ai/", "desc": "Copilot、Azure AI更新"},
            {"name": "Meta AI", "url": "https://ai.meta.com/blog/", "desc": "Llama模型、PyTorch动态"},
            {"name": "NVIDIA AI", "url": "https://nvidianews.nvidia.com/", "desc": "芯片、CUDA、生成式AI"},
            {"name": "Amazon Bedrock", "url": "https://aws.amazon.com/blogs/machine-learning/", "desc": "AWS机器学习服务"},
        ],
        "📰 中文AI资讯": [
            {"name": "机器之心", "url": "https://www.jiqizhixin.com/", "desc": "中文AI前沿资讯"},
            {"name": "量子位", "url": "https://www.qbitai.com/", "desc": "AI技术和产业动态"},
            {"name": "InfoQ AI前线", "url": "https://www.infoq.cn/topic/AI", "desc": "技术趋势深度分析"},
        ],
        "🔧 开发工具": [
            {"name": "LangChain", "url": "https://blog.langchain.dev/", "desc": "LLM应用开发框架"},
            {"name": "LlamaIndex", "url": "https://www.llamaindex.ai/blog", "desc": "RAG和数据连接"},
            {"name": "Vercel AI SDK", "url": "https://vercel.com/blog/ai", "desc": "AI应用部署和开发"},
        ],
        "💡 关注关键词": "GPT-5、Claude 4、Gemini Ultra、Sora、AI Agent、多模态、推理模型、端侧AI"
    }
    
    return outline

def format_feishu_card(outline):
    """格式化为飞书卡片"""
    today = datetime.now().strftime('%m月%d日')
    weekday = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][datetime.now().weekday()]
    
    elements = []
    
    # 头部说明
    elements.append({
        "tag": "div",
        "text": {
            "tag": "lark_md",
            "content": f"**📅 {today} {weekday} AI业界资讯地图**\n🤖 每天早上10点推送，助你跟进AI最新发展\n💡 点击下方链接查看各平台最新动态"
        }
    })
    elements.append({"tag": "hr"})
    
    # 各分类内容
    for category, items in outline.items():
        if category == "💡 关注关键词":
            continue
            
        elements.append({
            "tag": "div",
            "text": {
                "tag": "lark_md",
                "content": f"**{category}**"
            }
        })
        
        # 构建链接列表
        content_lines = []
        for item in items:
            name = item['name']
            url = item['url']
            desc = item['desc']
            content_lines.append(f"• **[{name}]({url})** - {desc}")
        
        elements.append({
            "tag": "div",
            "text": {
                "tag": "lark_md",
                "content": "\n".join(content_lines)
            }
        })
        elements.append({"tag": "hr"})
    
    # 关键词提示
    keywords = outline.get("💡 关注关键词", "")
    elements.append({
        "tag": "div",
        "text": {
            "tag": "lark_md",
            "content": f"**🔍 近期关注关键词**\n`{keywords}`"
        }
    })
    
    # 底部提示
    elements.append({
        "tag": "note",
        "elements": [
            {
                "tag": "plain_text",
                "content": "⏰ 每日10:00自动推送 | 📮 点击链接查看最新内容 | 🔧 可根据需要定制"
            }
        ]
    })
    
    message = {
        "msg_type": "interactive",
        "card": {
            "config": {
                "wide_screen_mode": True
            },
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": f"🤖 AI业界每日速递 - {today}"
                },
                "template": "blue"
            },
            "elements": elements
        }
    }
    
    return message

def send_to_feishu(message, max_retries=3):
    """发送到飞书，带重试机制"""
    for attempt in range(max_retries):
        try:
            response = requests.post(
                FEISHU_WEBHOOK_URL,
                json=message,
                timeout=15
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get("code") == 0:
                    print("✅ 飞书推送成功")
                    return True
                else:
                    error_msg = result.get('msg', '')
                    print(f"❌ 飞书返回错误: {error_msg}")
                    # 频率限制时重试
                    if "frequency limited" in error_msg.lower() and attempt < max_retries - 1:
                        wait_time = 5 * (attempt + 1)
                        print(f"⏳ 频率限制，等待 {wait_time} 秒后重试...")
                        time.sleep(wait_time)
                        continue
                    return False
            else:
                print(f"❌ HTTP错误: {response.status_code}")
                if attempt < max_retries - 1:
                    time.sleep(3)
                    continue
                return False
                
        except Exception as e:
            print(f"❌ 发送失败: {e}")
            if attempt < max_retries - 1:
                time.sleep(3)
                continue
            return False
    
    return False

def main():
    """主函数"""
    print("🤖 AI新闻每日推送启动...")
    print("=" * 50)
    
    # 生成资讯大纲
    outline = generate_daily_outline()
    
    # 统计
    total = sum(len(v) for k, v in outline.items() if isinstance(v, list))
    print(f"📊 整理了 {total} 个AI资讯源")
    
    # 格式化为飞书卡片
    message = format_feishu_card(outline)
    
    # 发送到飞书
    if send_to_feishu(message):
        print("=" * 50)
        print("🎉 任务完成！飞书已收到AI资讯地图")
        return True
    else:
        print("=" * 50)
        print("❌ 推送失败")
        return False

if __name__ == "__main__":
    main()
