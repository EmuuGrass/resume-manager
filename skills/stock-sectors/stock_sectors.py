#!/usr/bin/env python3
"""
A股板块涨跌排行技能
Moltbot Skill: Stock Sectors Ranking
"""

import os
import sys
import json
import time
import requests
from datetime import datetime
from typing import Dict, List, Optional, Tuple

class StockSectorsSkill:
    """A股板块涨跌排行技能"""
    
    def __init__(self):
        self.name = "stock-sectors"
        self.version = "1.0.0"
        self.author = "投资分析助手"
        self.description = "获取A股板块实时涨跌排行"
        
        # API配置
        # 注意：fid=f3 会过滤只返回热门板块，改用 fid=f12(代码排序)获取全部板块
        self.api_config = {
            "eastmoney": {
                "url": "http://push2.eastmoney.com/api/qt/clist/get",
                "params": {
                    "pn": 1,
                    "pz": 100,
                    "po": 1,
                    "np": 1,
                    "ut": "bd1d9ddb04089700cf9c27f6f7426281",
                    "fltt": 2,
                    "invt": 2,
                    "fid": "f12",  # 按代码排序，获取全部板块
                    "fs": "m:90 t:2",
                    "fields": "f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f12,f13,f14,f15,f16,f17,f18,f20,f21,f23,f24,f25,f26,f22,f33,f11,f62,f128,f136,f115,f152",
                }
            }
        }
        
        # 缓存设置
        self.cache_duration = 300  # 5分钟
        self.last_fetch_time = 0
        self.cached_data = None
        
    def get_sectors_data(self, force_refresh: bool = False) -> Optional[List[Dict]]:
        """获取板块数据（带缓存）"""
        current_time = time.time()
        
        # 检查缓存
        if not force_refresh and self.cached_data and (current_time - self.last_fetch_time) < self.cache_duration:
            return self.cached_data
        
        try:
            # 从东方财富获取数据
            params = self.api_config["eastmoney"]["params"].copy()
            params["_"] = int(current_time * 1000)
            
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Referer": "http://quote.eastmoney.com/"
            }
            
            response = requests.get(
                self.api_config["eastmoney"]["url"],
                params=params,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get("rc") == 0 and data.get("data"):
                    stocks = data["data"]["diff"]
                    
                    # 解析数据
                    sectors = []
                    for item in stocks:
                        sector = {
                            "name": item.get("f14", "未知板块"),
                            "code": item.get("f12", ""),
                            "change": item.get("f3", 0),  # 涨跌幅
                            "price": item.get("f2", 0),   # 最新价
                            "amount": item.get("f6", 0),  # 成交额（万元）
                            "leader": item.get("f128", ""),  # 领涨股
                            "leader_change": item.get("f136", 0),  # 领涨股涨幅
                            "turnover": item.get("f8", 0),  # 换手率
                            "amplitude": item.get("f7", 0),  # 振幅
                        }
                        sectors.append(sector)
                    
                    # 更新缓存
                    self.cached_data = sectors
                    self.last_fetch_time = current_time
                    
                    return sectors
                    
        except Exception as e:
            print(f"获取数据失败: {e}", file=sys.stderr)
        
        return None
    
    def format_output(self, sectors: List[Dict], detailed: bool = False) -> str:
        """格式化输出"""
        if not sectors:
            return "❌ 无法获取板块数据，请稍后重试。"
        
        # 按涨跌幅排序
        sectors.sort(key=lambda x: x["change"], reverse=True)
        
        output = []
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        # 标题
        output.append(f"📊 A股板块涨跌排行 - {current_time}")
        output.append("=" * 70)
        
        # 上涨前十
        output.append("\n🚀 今日上涨前十板块:")
        output.append("-" * 70)
        
        for i, sector in enumerate(sectors[:10], 1):
            change = sector["change"]
            name = sector["name"]
            leader = sector.get("leader", "")
            leader_change = sector.get("leader_change", 0)
            
            if leader and leader_change:
                output.append(f"{i:2d}. {name:15} {change:>6.2f}%  领涨: {leader} ({leader_change:.2f}%)")
            else:
                output.append(f"{i:2d}. {name:15} {change:>6.2f}%")
            
            # 详细模式显示更多信息
            if detailed:
                amount = sector.get("amount", 0)
                if amount > 0:
                    output.append(f"     成交额: {amount/10000:.2f}亿  换手: {sector.get('turnover', 0):.2f}%")
        
        # 下跌前十
        output.append("\n📉 今日下跌前十板块:")
        output.append("-" * 70)
        
        for i, sector in enumerate(sectors[-10:], 1):
            change = sector["change"]
            name = sector["name"]
            output.append(f"{i:2d}. {name:15} {change:>6.2f}%")
            
            if detailed:
                amount = sector.get("amount", 0)
                if amount > 0:
                    output.append(f"     成交额: {amount/10000:.2f}亿")
        
        # 统计信息
        up_count = sum(1 for s in sectors if s["change"] > 0)
        down_count = sum(1 for s in sectors if s["change"] < 0)
        flat_count = sum(1 for s in sectors if s["change"] == 0)
        avg_change = sum(s["change"] for s in sectors) / len(sectors) if sectors else 0
        
        output.append(f"\n📈 板块统计: 上涨{up_count}个, 下跌{down_count}个, 平盘{flat_count}个, 平均涨跌{avg_change:.2f}%")
        
        # 投资建议
        output.append("\n🎯 投资建议:")
        if avg_change > 1.0:
            output.append("   📈 市场情绪积极，可适当参与强势板块")
        elif avg_change > 0:
            output.append("   📊 市场温和上涨，关注资金流入板块")
        else:
            output.append("   ⚠️  市场偏弱，注意控制仓位")
        
        # 热点提示
        top_sectors = sectors[:3]
        if top_sectors:
            output.append(f"   🔥 热点板块: {', '.join(s['name'] for s in top_sectors)}")
        
        output.append("\n💡 提示: 投资有风险，数据仅供参考")
        
        return "\n".join(output)
    
    def get_investment_advice(self, sectors: List[Dict]) -> str:
        """生成投资建议"""
        if not sectors:
            return "暂无数据，无法提供建议。"
        
        # 分析市场状态
        up_count = sum(1 for s in sectors if s["change"] > 0)
        total_count = len(sectors)
        up_ratio = up_count / total_count if total_count > 0 else 0
        
        avg_change = sum(s["change"] for s in sectors) / total_count if total_count > 0 else 0
        
        # 找出强势板块
        strong_sectors = [s for s in sectors if s["change"] > 2.0]
        weak_sectors = [s for s in sectors if s["change"] < -1.0]
        
        advice = []
        
        # 市场判断
        if up_ratio > 0.7 and avg_change > 1.0:
            advice.append("✅ 市场处于强势状态，赚钱效应明显")
        elif up_ratio > 0.5:
            advice.append("📊 市场震荡偏强，结构性机会较多")
        else:
            advice.append("⚠️  市场偏弱，注意风险控制")
        
        # 板块建议
        if strong_sectors:
            top_3 = sorted(strong_sectors, key=lambda x: x["change"], reverse=True)[:3]
            sector_names = [s["name"] for s in top_3]
            advice.append(f"🔥 关注强势板块: {', '.join(sector_names)}")
        
        if weak_sectors:
            bottom_3 = sorted(weak_sectors, key=lambda x: x["change"])[:3]
            sector_names = [s["name"] for s in bottom_3]
            advice.append(f"📉 回避弱势板块: {', '.join(sector_names)}")
        
        # 操作建议
        if avg_change > 1.5:
            advice.append("🎯 操作建议: 可适当参与热点，注意不要追高")
        elif avg_change > 0:
            advice.append("🎯 操作建议: 精选个股，控制仓位")
        else:
            advice.append("🎯 操作建议: 保持谨慎，等待企稳")
        
        return "\n".join(advice)
    
    def run(self, args: List[str] = None) -> str:
        """运行技能"""
        try:
            # 解析参数
            detailed = False
            force_refresh = False
            
            if args:
                for arg in args:
                    if arg in ["详细", "detail", "-d", "--detail"]:
                        detailed = True
                    elif arg in ["刷新", "refresh", "-r", "--refresh"]:
                        force_refresh = True
                    elif arg in ["帮助", "help", "-h", "--help"]:
                        return self.help()
            
            # 获取数据
            sectors = self.get_sectors_data(force_refresh)
            
            if not sectors:
                return "❌ 无法获取板块数据，请检查网络连接或稍后重试。"
            
            # 格式化输出
            output = self.format_output(sectors, detailed)
            
            return output
            
        except Exception as e:
            return f"❌ 技能执行出错: {str(e)}"
    
    def help(self) -> str:
        """显示帮助信息"""
        help_text = [
            "📊 A股板块涨跌排行技能",
            "=" * 40,
            "使用方法:",
            "  /板块排行              # 查看板块排行",
            "  /板块排行 详细         # 显示详细信息",
            "  /板块排行 刷新         # 强制刷新数据",
            "  /板块排行 帮助         # 显示此帮助",
            "",
            "别名:",
            "  /板块行情, /sectors, /stock-sectors",
            "",
            "功能:",
            "  • 显示上涨前十和下跌前十板块",
            "  • 显示领涨股票和涨幅",
            "  • 统计市场整体情况",
            "  • 提供投资建议",
            "",
            "数据来源: 东方财富 (实时更新)",
            "缓存时间: 5分钟",
            "",
            "作者: 投资分析助手",
            "版本: 1.0.0"
        ]
        
        return "\n".join(help_text)

def main():
    """命令行入口"""
    skill = StockSectorsSkill()
    
    # 获取参数
    args = sys.argv[1:] if len(sys.argv) > 1 else []
    
    # 运行技能
    result = skill.run(args)
    print(result)

if __name__ == "__main__":
    main()