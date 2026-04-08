#!/usr/bin/env python3
"""
测试版每日行业报告
"""

from datetime import datetime

def generate_simple_report():
    """生成简化版报告"""
    current_time = datetime.now()
    report_date = current_time.strftime("%Y年%m月%d日")
    report_time = current_time.strftime("%H:%M")
    
    output = []
    
    # 报告标题
    output.append(f"📈 【{report_date}】5大核心赛道日报")
    output.append("=" * 70)
    output.append(f"📅 报告时间: {report_time}")
    output.append(f"🎯 跟踪板块: 电网 | 光伏 | 半导体 | AI | 新能源汽车")
    output.append("")
    
    # 板块表现（模拟数据）
    output.append("🚀 今日板块表现对比:")
    output.append("-" * 70)
    
    sectors = [
        ("电网", 2.5, "中国西电", 4.2),
        ("光伏", 4.8, "阳光电源", 6.5),
        ("半导体", 3.2, "韦尔股份", 5.1),
        ("AI", 1.8, "科大讯飞", 3.4),
        ("新能源汽车", 0.9, "比亚迪", 2.1)
    ]
    
    for sector_name, change, leader, leader_change in sectors:
        if change > 2:
            emoji = "🔥"
        elif change > 0:
            emoji = "📈"
        else:
            emoji = "📉"
        
        output.append(f"{emoji} {sector_name:8} {change:>6.2f}%  领涨: {leader} ({leader_change:.2f}%)")
    
    # 投资建议
    output.append("")
    output.append("🎯 投资建议:")
    output.append("-" * 70)
    output.append("1. 重点关注光伏、半导体板块")
    output.append("2. 适度参与电网、AI板块")
    output.append("3. 新能源汽车等待企稳")
    output.append("4. 总体策略: 控制仓位，不追高")
    
    # 明日展望
    output.append("")
    output.append("🔮 明日展望:")
    output.append("-" * 70)
    output.append("1. 继续关注科技成长主线")
    output.append("2. 观察资金是否持续流入")
    output.append("3. 注意板块轮动节奏")
    
    output.append("")
    output.append("💡 数据来源: 模拟数据 | 报告生成: 投资分析助手")
    output.append("📝 投资有风险，入市需谨慎")
    
    return "\n".join(output)

if __name__ == "__main__":
    print(generate_simple_report())