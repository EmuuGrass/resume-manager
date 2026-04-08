#!/usr/bin/env python3
"""
每日行业报告系统 - 修复版
"""

from datetime import datetime

class DailyIndustryReport:
    """每日行业报告系统"""
    
    def __init__(self):
        self.name = "daily-industry-report"
        self.version = "1.0.0"
        
        # 关注的5大核心赛道
        self.target_sectors = [
            ("电网", "电力设备、特高压、智能电网"),
            ("光伏", "光伏设备、储能、逆变器"),
            ("半导体", "芯片设计、制造、封测"),
            ("AI", "人工智能、算力、大模型"),
            ("新能源汽车", "整车、电池、零部件")
        ]
    
    def generate_report(self, detailed: bool = False) -> str:
        """生成行业报告"""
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
        
        # 模拟数据 - 实际应该从API获取
        sector_data = [
            ("电网", 2.5, "中国西电", 4.2),
            ("光伏", 4.8, "阳光电源", 6.5),
            ("半导体", 3.2, "韦尔股份", 5.1),
            ("AI", 1.8, "科大讯飞", 3.4),
            ("新能源汽车", 0.9, "比亚迪", 2.1)
        ]
        
        # 板块表现对比
        output.append("🚀 今日板块表现对比:")
        output.append("-" * 70)
        
        for sector_name, change, leader, leader_change in sector_data:
            if change > 2:
                emoji = "🔥"
            elif change > 0:
                emoji = "📈"
            else:
                emoji = "📉"
            
            # 确保change是数字类型
            change_num = float(change) if isinstance(change, (int, float, str)) else 0.0
            leader_change_num = float(leader_change) if isinstance(leader_change, (int, float, str)) else 0.0
            
            output.append(f"{emoji} {sector_name:8} {change_num:>6.2f}%  领涨: {leader} ({leader_change_num:.2f}%)")
        
        # 详细分析
        if detailed:
            output.append("")
            output.append("🔍 详细分析:")
            output.append("-" * 70)
            
            for sector_name, description in self.target_sectors:
                output.append(f"\n📊 {sector_name}板块:")
                output.append(f"   关注领域: {description}")
                output.append(f"   投资逻辑: {self.get_sector_logic(sector_name)}")
        
        # 资金流向分析
        output.append("")
        output.append("💰 资金流向分析:")
        output.append("-" * 70)
        
        changes = [float(data[1]) for data in sector_data]
        avg_change = sum(changes) / len(changes) if changes else 0
        
        if avg_change > 1.0:
            output.append("📈 整体资金流入明显，市场情绪积极")
            output.append("   主力资金偏好科技成长板块")
        elif avg_change > 0:
            output.append("📊 资金温和流入，结构性机会为主")
            output.append("   关注资金持续流入的细分领域")
        else:
            output.append("⚠️  资金流出压力，注意风险控制")
            output.append("   等待企稳信号，控制仓位")
        
        # 技术趋势判断
        output.append("")
        output.append("📊 技术趋势判断:")
        output.append("-" * 70)
        
        strong_sectors = [name for name, change, _, _ in sector_data if float(change) > 1.0]
        weak_sectors = [name for name, change, _, _ in sector_data if float(change) < 0]
        
        if strong_sectors:
            output.append(f"✅ 强势板块: {', '.join(strong_sectors)}")
            output.append("   趋势向上，可适当关注")
        
        if weak_sectors:
            output.append(f"📉 弱势板块: {', '.join(weak_sectors)}")
            output.append("   等待企稳，谨慎参与")
        
        # 投资建议
        output.append("")
        output.append("🎯 投资建议:")
        output.append("-" * 70)
        
        sorted_sectors = sorted(sector_data, key=lambda x: float(x[1]), reverse=True)
        top_sector = sorted_sectors[0][0] if sorted_sectors else ""
        bottom_sector = sorted_sectors[-1][0] if sorted_sectors else ""
        
        output.append(f"1. 重点关注: {top_sector}板块")
        output.append(f"   领涨效应明显，资金关注度高")
        
        if len(sorted_sectors) > 1:
            output.append(f"2. 适度参与: {sorted_sectors[1][0]}板块")
            output.append(f"   跟随市场热点，控制仓位")
        
        output.append(f"3. 谨慎对待: {bottom_sector}板块")
        output.append(f"   等待企稳信号，不宜盲目抄底")
        
        output.append("4. 总体策略:")
        if avg_change > 1.5:
            output.append("   市场强势，可适当提高仓位，关注龙头个股")
        elif avg_change > 0:
            output.append("   震荡偏强，精选个股，波段操作")
        else:
            output.append("   市场偏弱，控制仓位，等待右侧机会")
        
        # 明日展望
        output.append("")
        output.append("🔮 明日展望:")
        output.append("-" * 70)
        
        output.append("1. 继续关注科技成长主线")
        output.append("2. 观察资金是否持续流入")
        output.append("3. 注意板块轮动节奏")
        output.append("4. 控制风险，不追高")
        
        # 风险提示
        output.append("")
        output.append("⚠️  风险提示:")
        output.append("-" * 70)
        output.append("1. 市场波动风险")
        output.append("2. 政策变化风险")
        output.append("3. 个股业绩风险")
        output.append("4. 外部环境风险")
        
        output.append("")
        output.append("💡 数据来源: 模拟数据 | 报告生成: 投资分析助手")
        output.append("📝 投资有风险，入市需谨慎")
        
        return "\n".join(output)
    
    def get_sector_logic(self, sector_name: str) -> str:
        """获取板块投资逻辑"""
        logic_map = {
            "电网": "双碳目标+电网升级+特高压建设，政策支持明确",
            "光伏": "新能源转型+技术降本+全球需求增长，长期景气度高",
            "半导体": "国产替代+自主可控+周期复苏，科技自立核心",
            "AI": "技术突破+应用落地+算力需求，数字经济引擎",
            "新能源汽车": "渗透率提升+智能化升级+出海加速，成长空间大"
        }
        return logic_map.get(sector_name, "长期成长性看好")
    
    def run(self, args: list = None) -> str:
        """运行报告生成"""
        detailed = False
        
        if args:
            for arg in args:
                if arg in ["详细", "detail", "-d", "--detail"]:
                    detailed = True
                elif arg in ["帮助", "help", "-h", "--help"]:
                    return self.help()
        
        return self.generate_report(detailed)
    
    def help(self) -> str:
        """显示帮助信息"""
        help_text = [
            "📈 每日行业报告系统",
            "=" * 50,
            "为兄嘚生成5大核心赛道每日报告:",
            "  1. 电网（电力设备、特高压、智能电网）",
            "  2. 光伏（光伏设备、储能、逆变器）",
            "  3. 半导体（芯片设计、制造、封测）",
            "  4. AI（人工智能、算力、大模型）",
            "  5. 新能源汽车（整车、电池、零部件）",
            "",
            "使用方法:",
            "  /行业报告              # 生成今日报告",
            "  /行业报告 详细         # 详细版报告",
            "  /行业报告 帮助         # 显示此帮助",
            "",
            "别名:",
            "  /每日报告, /industry-report",
            "",
            "报告内容:",
            "  • 板块表现对比",
            "  • 领涨个股分析",
            "  • 资金流向分析",
            "  • 技术趋势判断",
            "  • 投资建议和明日展望",
            "",
            "数据来源: 模拟数据（后续接入实时API）",
            "作者: 投资分析助手",
            "版本: 1.0.0"
        ]
        
        return "\n".join(help_text)

def main():
    """命令行入口"""
    report = DailyIndustryReport()
    
    import sys
    args = sys.argv[1:] if len(sys.argv) > 1 else []
    
    result = report.run(args)
    print(result)

if __name__ == "__main__":
    main()