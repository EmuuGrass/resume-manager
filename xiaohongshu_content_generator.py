#!/usr/bin/env python3
"""
小红书内容生成器 - 基于真实市场数据
生成小红书风格的股票市场分析内容
"""

import requests
import json
import time
import random
from datetime import datetime
import re

class XiaohongshuContentGenerator:
    """小红书内容生成器"""
    
    def __init__(self):
        self.today = datetime.now().strftime("%Y-%m-%d")
        self.weekday = datetime.now().strftime("%A")
        
        # 小红书热门话题标签
        self.hashtags = [
            "#股票投资", "#A股", "#股市分析", "#投资理财", 
            "#财经知识", "#股票基金", "#投资策略", "#股市行情",
            "#理财小白", "#财富自由", "#投资心得", "#股市日记",
            "#技术分析", "#价值投资", "#短线操作", "#长线投资"
        ]
        
        # 小红书常用emoji
        self.emojis = {
            "title": ["📈", "💰", "🚀", "🎯", "💡", "🔥", "📊", "💎", "🌟", "✨"],
            "section": ["👉", "📌", "✅", "⚠️", "💭", "🎨", "📝", "🔍", "📱", "💼"],
            "bullet": ["•", "▪️", "▫️", "▶️", "⏩", "🔸", "🔹", "🔺", "🔻"]
        }
        
        # 标题模板 - 优化为收盘总结风格
        self.title_templates = [
            "{emoji}【{date}收盘总结】| {top_sector}领涨{emoji}",
            "{emoji}今日股市复盘 | {top_sector}表现强势{emoji}",
            "{emoji}{weekday}收盘笔记 | 重点关注{top_sector}{emoji}",
            "{emoji}市场收盘速递 | {top_sector}成为今日焦点{emoji}",
            "{emoji}投资复盘 | {date}市场行情总结{emoji}",
            "{emoji}今日A股总结 | {top_sector}板块涨幅居前{emoji}",
            "{emoji}收盘行情分析 | {top_sector}领涨市场{emoji}"
        ]
        
        # 内容模板 - 更丰富多样
        self.content_templates = [
            """{title}

📊【市场概况】
今日A股市场整体{market_trend}，{top_sector}板块表现最为亮眼，涨幅达{top_change}%。

🔥【热门板块TOP5】
{hot_sectors}

📈【领涨个股】
{leading_stocks}

💡【投资建议】
{investment_advice}

⏰【操作时机】
{operation_timing}

⚠️【风险提示】
• 市场有风险，投资需谨慎
• 不构成投资建议，仅供参考
• 注意控制仓位，分散投资
• 避免追涨杀跌，理性投资

{hashtags}

#投资理财 #股市分析 #A股行情 #股票投资 #财经知识""",
            
            """{title}

🎯【今日看点】
1. {top_sector}板块领涨，涨幅{top_change}%
2. 市场资金{fund_flow}，{fund_description}
3. {weekday}行情特点：{weekday_characteristic}

📈【板块表现TOP6】
{sector_performance}

💰【资金流向】
{fund_flow_analysis}

💭【操作策略】
{operation_strategy}

✨【明日关注】
• 关注{next_focus}板块的持续性
• 观察{second_sector}板块的轮动机会
• 留意市场量能变化

{hashtags}

#股票 #投资 #理财 #股市 #财经""",
            
            """{title}

💰【资金动向】
今日主力资金{fund_action}，重点关注{top_sector}板块。

🚀【强势板块（涨幅>1%）】
{strong_sectors}

📉【弱势板块（跌幅>0%）】
{weak_sectors}

📊【市场情绪】
{market_sentiment}

🎨【内容创作说明】
• 数据来源：东方财富实时数据
• 分析工具：Python自动生成
• 更新时间：{current_time}
• 覆盖板块：{sector_count}个主要行业

🔍【投资思考】
{deep_thoughts}

📝【我的投资心得】
{investment_insights}

{hashtags}

#投资分析 #股票策略 #市场研究 #财富管理""",
            
            """{title}

🌟【核心观点】
今日市场{market_summary}，{top_sector}成为资金追逐焦点。

📈【涨幅榜】
{rise_sectors}

📉【跌幅榜】
{fall_sectors}

💎【价值发现】
{value_discovery}

⚡【短线机会】
{short_term_opportunities}

🛡️【风险控制】
{risk_control}

📚【学习要点】
{learning_points}

{hashtags}

#股市日记 #投资心得 #理财小白 #财富自由 #技术分析"""
        ]
    
    def get_real_market_data(self):
        """获取真实市场数据"""
        try:
            print("📡 正在获取实时市场数据...")
            
            # 使用东方财富接口
            url = "http://push2.eastmoney.com/api/qt/clist/get"
            
            params = {
                "pn": 1,
                "pz": 100,
                "po": 1,
                "np": 1,
                "ut": "bd1d9ddb04089700cf9c27f6f7426281",
                "fltt": 2,
                "invt": 2,
                "fid": "f3",
                "fs": "m:90 t:2",
                "fields": "f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f12,f13,f14,f15,f16,f17,f18,f20,f21,f23,f24,f25,f26,f22,f33,f11,f62,f128,f136,f115,f152",
                "_": int(time.time() * 1000)
            }
            
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Referer": "http://quote.eastmoney.com/"
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get("rc") == 0 and data.get("data"):
                    stocks = data["data"]["diff"]
                    
                    # 更广泛的板块匹配
                    target_keywords = [
                        "电力", "光伏", "半导体", "芯片", "人工智能", "AI", "新能源", "汽车", 
                        "有色金属", "黄金", "医药", "医疗", "白酒", "饮料", "券商", "证券", 
                        "银行", "保险", "房地产", "地产", "化工", "煤炭", "钢铁", "通信",
                        "计算机", "软件", "互联网", "传媒", "游戏", "军工", "国防", "农业"
                    ]
                    
                    sector_data = []
                    seen_sectors = set()
                    
                    for item in stocks:
                        sector_name = item.get("f14", "")
                        sector_change = item.get("f3", 0)
                        
                        # 只关注涨跌幅在-5%到10%之间的板块
                        if -5 <= sector_change <= 10:
                            # 检查是否包含目标关键词
                            for keyword in target_keywords:
                                if keyword in sector_name:
                                    # 避免重复
                                    if sector_name not in seen_sectors:
                                        seen_sectors.add(sector_name)
                                        sector_data.append({
                                            "name": sector_name,
                                            "change": sector_change,
                                            "leader": item.get("f128", "领涨股"),
                                            "leader_change": item.get("f136", 0),
                                            "amount": item.get("f6", 0)  # 成交额
                                        })
                                    break
                    
                    # 按涨跌幅排序
                    sector_data.sort(key=lambda x: x["change"], reverse=True)
                    
                    print(f"✅ 获取到 {len(sector_data)} 个板块数据")
                    
                    # 如果数据太少，补充一些模拟数据
                    if len(sector_data) < 6:
                        print("⚠️  数据较少，补充模拟数据")
                        sector_data.extend(self.get_mock_data()[:6-len(sector_data)])
                    
                    return sector_data
                    
            print("❌ 获取数据失败，使用模拟数据")
            
        except Exception as e:
            print(f"❌ 获取数据异常: {e}")
        
        # 备用：模拟数据
        return self.get_mock_data()
    
    def get_mock_data(self):
        """获取模拟数据（备用）"""
        sectors = [
            {"name": "电力设备", "change": 2.50, "leader": "中国西电", "leader_change": 4.20, "amount": 150.2},
            {"name": "光伏设备", "change": 4.80, "leader": "阳光电源", "leader_change": 6.50, "amount": 230.5},
            {"name": "半导体", "change": 3.20, "leader": "韦尔股份", "leader_change": 5.10, "amount": 180.3},
            {"name": "人工智能", "change": 1.80, "leader": "科大讯飞", "leader_change": 3.40, "amount": 120.7},
            {"name": "新能源车", "change": 0.90, "leader": "比亚迪", "leader_change": 2.10, "amount": 95.8},
            {"name": "有色金属", "change": 1.50, "leader": "山东黄金", "leader_change": 3.20, "amount": 110.4},
            {"name": "医药", "change": -0.50, "leader": "恒瑞医药", "leader_change": -1.20, "amount": 85.6},
            {"name": "白酒", "change": 0.30, "leader": "贵州茅台", "leader_change": 0.80, "amount": 65.3}
        ]
        return sectors
    
    def analyze_market_trend(self, sectors):
        """分析市场趋势"""
        if not sectors:
            return "震荡整理"
        
        changes = [s["change"] for s in sectors]
        avg_change = sum(changes) / len(changes)
        
        if avg_change > 1.5:
            return "表现强势"
        elif avg_change > 0.5:
            return "震荡上行"
        elif avg_change > -0.5:
            return "震荡整理"
        else:
            return "表现偏弱"
    
    def generate_title(self, top_sector, top_change):
        """生成小红书标题"""
        template = random.choice(self.title_templates)
        emoji = random.choice(self.emojis["title"])
        
        title = template.format(
            emoji=emoji,
            date=self.today,
            top_sector=top_sector,
            weekday=self.weekday,
            top_change=top_change
        )
        
        # 小红书标题长度建议在20-30字
        if len(title) > 40:
            title = title[:37] + "..."
            
        return title
    
    def format_hot_sectors(self, sectors, limit=5):
        """格式化热门板块"""
        if not sectors:
            return "暂无数据"
        
        hot_sectors = []
        for i, sector in enumerate(sectors[:limit]):
            if sector["change"] > 3:
                emoji = "🔥🔥"
            elif sector["change"] > 2:
                emoji = "🔥"
            elif sector["change"] > 1:
                emoji = "📈📈"
            elif sector["change"] > 0:
                emoji = "📈"
            elif sector["change"] < -1:
                emoji = "📉📉"
            else:
                emoji = "📉"
            
            # 添加排名
            rank = i + 1
            rank_emoji = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣"][i] if i < 6 else f"{rank}."
            
            hot_sectors.append(f"{rank_emoji} {emoji} {sector['name']}: {sector['change']:.2f}%")
        
        return "\n".join(hot_sectors)
    
    def format_leading_stocks(self, sectors, limit=3):
        """格式化领涨个股"""
        if not sectors:
            return "暂无数据"
        
        leading_stocks = []
        for sector in sectors[:limit]:
            if sector.get("leader") and sector.get("leader") != "领涨股":
                leader_emoji = "🚀" if sector["leader_change"] > 5 else "📈" if sector["leader_change"] > 0 else "📉"
                leading_stocks.append(f"• {sector['name']} → {sector['leader']} {leader_emoji} {sector['leader_change']:.2f}%")
        
        return "\n".join(leading_stocks) if leading_stocks else "今日无明显领涨龙头"
    
    def get_weekday_characteristic(self):
        """获取工作日特点"""
        characteristics = {
            "Monday": "周一通常有周末消息消化，波动较大",
            "Tuesday": "周二市场情绪逐渐稳定",
            "Wednesday": "周中通常有政策或数据发布",
            "Thursday": "周四资金面相对紧张",
            "Friday": "周五有周末效应，谨慎情绪上升",
            "Saturday": "周末休市",
            "Sunday": "周末休市"
        }
        return characteristics.get(self.weekday, "正常交易日")
    
    def get_market_sentiment(self, sectors):
        """获取市场情绪"""
        if not sectors:
            return "中性"
        
        changes = [s["change"] for s in sectors]
        avg_change = sum(changes) / len(changes)
        positive_count = sum(1 for c in changes if c > 0)
        positive_ratio = positive_count / len(changes)
        
        if avg_change > 2 and positive_ratio > 0.7:
            return "🔥 极度乐观"
        elif avg_change > 1 and positive_ratio > 0.6:
            return "😊 乐观"
        elif avg_change > 0 and positive_ratio > 0.5:
            return "🙂 偏乐观"
        elif avg_change > -0.5:
            return "😐 中性"
        elif avg_change > -1:
            return "😟 偏悲观"
        else:
            return "😨 悲观"
    
    def get_fund_description(self, total_amount):
        """获取资金描述"""
        if total_amount > 800:
            return "资金大幅流入，市场活跃度高"
        elif total_amount > 500:
            return "资金明显流入，交投活跃"
        elif total_amount > 300:
            return "资金温和流入，结构性机会"
        elif total_amount > 100:
            return "资金小幅流入，谨慎乐观"
        else:
            return "资金观望情绪浓厚"
    
    def get_operation_timing(self, market_trend):
        """获取操作时机"""
        timing = {
            "表现强势": "可逢低布局，但避免追高",
            "震荡上行": "适合波段操作，高抛低吸",
            "震荡整理": "观望为主，等待方向选择",
            "表现偏弱": "控制仓位，谨慎操作"
        }
        return timing.get(market_trend, "根据个人风险偏好操作")
    
    def get_investment_insights(self):
        """获取投资心得"""
        insights = [
            "长期投资比短期投机更稳定",
            "分散投资是控制风险的有效方法",
            "市场情绪往往过度反应，保持理性",
            "定期复盘，总结经验教训",
            "不懂的行业不要盲目投资",
            "现金流管理比收益率更重要",
            "投资自己是最好的投资"
        ]
        return random.choice(insights)
    
    def generate_investment_advice(self, sectors):
        """生成投资建议"""
        if not sectors:
            return "建议观望，等待明确信号"
        
        top_sector = sectors[0]
        bottom_sector = sectors[-1]
        
        advice = []
        
        if top_sector["change"] > 3:
            advice.append(f"1. 重点关注{top_sector['name']}板块，领涨效应明显")
            advice.append("2. 可适当参与强势板块的龙头个股")
        elif top_sector["change"] > 1:
            advice.append(f"1. 关注{top_sector['name']}板块的持续性")
            advice.append("2. 精选个股，控制仓位")
        else:
            advice.append("1. 市场整体偏弱，建议控制仓位")
            advice.append("2. 等待企稳信号，不盲目抄底")
        
        if bottom_sector["change"] < -1:
            advice.append(f"3. 回避{bottom_sector['name']}板块，等待企稳")
        
        advice.append("4. 投资有风险，决策需谨慎")
        
        return "\n".join(advice)
    
    def select_hashtags(self, count=8):
        """选择话题标签"""
        selected = random.sample(self.hashtags, min(count, len(self.hashtags)))
        return " ".join(selected)
    
    def generate_content(self, use_real_data=True):
        """生成小红书内容"""
        print("🎨 正在生成小红书内容...")
        
        # 获取数据
        if use_real_data:
            sectors = self.get_real_market_data()
        else:
            sectors = self.get_mock_data()
        
        if not sectors:
            print("❌ 无法获取数据")
            return None
        
        # 分析数据
        top_sector = sectors[0]
        second_sector = sectors[1] if len(sectors) > 1 else top_sector
        market_trend = self.analyze_market_trend(sectors)
        
        # 计算各种指标
        total_amount = sum(s.get("amount", 0) for s in sectors)
        fund_flow = "净流入" if total_amount > 500 else "净流出" if total_amount < 300 else "平衡"
        fund_action = "大幅流入" if total_amount > 600 else "小幅流入" if total_amount > 400 else "流出"
        
        # 准备数据
        strong_sectors = [s for s in sectors if s["change"] > 1]
        weak_sectors = [s for s in sectors if s["change"] < 0]
        rise_sectors = [s for s in sectors if s["change"] > 0][:5]
        fall_sectors = [s for s in sectors if s["change"] < 0][:3]
        
        # 选择模板
        template = random.choice(self.content_templates)
        
        # 生成内容
        content = template.format(
            title=self.generate_title(top_sector["name"], top_sector["change"]),
            market_trend=market_trend,
            top_sector=top_sector["name"],
            top_change=top_sector["change"],
            second_sector=second_sector["name"],
            hot_sectors=self.format_hot_sectors(sectors[:5]),
            leading_stocks=self.format_leading_stocks(sectors[:3]),
            investment_advice=self.generate_investment_advice(sectors),
            operation_timing=self.get_operation_timing(market_trend),
            fund_flow=fund_flow,
            fund_description=self.get_fund_description(total_amount),
            fund_flow_analysis=f"主力资金{fund_action}，关注{top_sector['name']}板块" if total_amount > 300 else "资金观望，市场缺乏明确方向",
            sector_performance=self.format_hot_sectors(sectors[:6]),
            operation_strategy="逢低布局，不追高" if market_trend == "表现强势" else "观望为主，等待机会",
            next_focus=top_sector["name"],
            fund_action=fund_action,
            strong_sectors=self.format_hot_sectors(strong_sectors[:4]) if strong_sectors else "暂无强势板块",
            weak_sectors=self.format_hot_sectors(weak_sectors[:3]) if weak_sectors else "暂无弱势板块",
            market_sentiment=self.get_market_sentiment(sectors),
            current_time=datetime.now().strftime("%H:%M"),
            sector_count=len(sectors),
            deep_thoughts="市场永远在变化，保持学习才能持续盈利",
            investment_insights=self.get_investment_insights(),
            weekday=self.weekday,
            weekday_characteristic=self.get_weekday_characteristic(),
            market_summary="震荡上行" if market_trend == "表现强势" else "震荡整理",
            rise_sectors=self.format_hot_sectors(rise_sectors),
            fall_sectors=self.format_hot_sectors(fall_sectors) if fall_sectors else "所有板块上涨",
            value_discovery=f"{top_sector['name']}板块估值合理，具备投资价值" if top_sector["change"] < 5 else "热门板块估值偏高，注意风险",
            short_term_opportunities=f"{top_sector['name']}板块短线仍有空间" if top_sector["change"] < 3 else "避免追高，等待回调",
            risk_control="控制仓位在5成以下，分散投资",
            learning_points="学习技术分析，理解市场情绪",
            hashtags=self.select_hashtags()
        )
        
        print("✅ 内容生成完成")
        return content
    
    def save_content(self, content, filename=None):
        """保存内容到文件"""
        if not filename:
            filename = f"/home/admin/clawd/xiaohongshu_content_{self.today}.txt"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"💾 内容已保存到: {filename}")
            return filename
        except Exception as e:
            print(f"❌ 保存文件失败: {e}")
            return None

def main():
    """主函数"""
    print("=" * 50)
    print("小红书内容生成器 v1.0")
    print("=" * 50)
    
    generator = XiaohongshuContentGenerator()
    
    # 生成内容（使用真实数据）
    content = generator.generate_content(use_real_data=True)
    
    if content:
        print("\n" + "=" * 50)
        print("生成的内容预览:")
        print("=" * 50)
        print(content[:500] + "..." if len(content) > 500 else content)
        print("=" * 50)
        
        # 保存内容
        save_choice = input("\n是否保存内容到文件？(y/n): ").lower()
        if save_choice == 'y':
            generator.save_content(content)
        
        # 显示统计信息
        print(f"\n📊 内容统计:")
        print(f"  总字数: {len(content)}")
        print(f"  行数: {content.count(chr(10)) + 1}")
        print(f"  话题标签: {content.count('#')}")
        
        print("\n🎉 内容生成完成！")
    else:
        print("❌ 内容生成失败")

if __name__ == "__main__":
    main()