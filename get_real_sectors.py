#!/usr/bin/env python3
"""
获取真正的板块涨跌数据
使用东方财富板块接口
"""

import requests
import json
import time
from datetime import datetime

def get_sector_data():
    """获取板块真实数据"""
    try:
        print("📡 正在获取板块涨跌数据...")
        
        # 东方财富板块接口 - 修正版
        url = "http://push2.eastmoney.com/api/qt/clist/get"
        
        # 参数说明：m:90 t:2 表示板块
        params = {
            "pn": 1,
            "pz": 100,
            "po": 1,
            "np": 1,
            "ut": "bd1d9ddb04089700cf9c27f6f7426281",
            "fltt": 2,
            "invt": 2,
            "fid": "f3",
            "fs": "m:90 t:2",  # 这才是板块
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
                total = data["data"]["total"]
                stocks = data["data"]["diff"]
                
                print(f"✅ 获取到 {len(stocks)} 个板块数据")
                
                # 解析数据
                sectors = []
                for item in stocks:
                    sector = {
                        "name": item.get("f14", "未知板块"),
                        "code": item.get("f12", ""),
                        "change": item.get("f3", 0),  # 涨跌幅
                        "price": item.get("f2", 0),   # 最新价
                        "amount": item.get("f6", 0),  # 成交额
                        "leader": item.get("f128", ""),  # 领涨股
                        "leader_change": item.get("f136", 0)  # 领涨股涨幅
                    }
                    sectors.append(sector)
                
                # 按涨跌幅排序
                sectors.sort(key=lambda x: x["change"], reverse=True)
                
                return sectors
            else:
                print(f"❌ 数据格式异常: {data}")
        else:
            print(f"❌ 请求失败: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 获取数据失败: {e}")
    
    return []

def get_fallback_data():
    """备用方案：从网页解析"""
    try:
        print("\n🔄 尝试备用方案...")
        
        # 获取东方财富板块页面
        url = "http://quote.eastmoney.com/center/boardlist.html#boards-BK06551"
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        
        if response.status_code == 200:
            content = response.text
            
            # 简单解析（实际应该用BeautifulSoup）
            import re
            
            # 查找板块数据
            pattern = r'"f14":"([^"]+)".*?"f3":([-]?\d+\.?\d*)'
            matches = re.findall(pattern, content)
            
            if matches:
                sectors = []
                for name, change in matches[:30]:  # 取前30个
                    sectors.append({
                        "name": name,
                        "change": float(change)
                    })
                
                sectors.sort(key=lambda x: x["change"], reverse=True)
                return sectors
                
    except Exception as e:
        print(f"备用方案失败: {e}")
    
    return []

def main():
    print(f"📊 A股板块涨跌排行 - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 70)
    
    # 尝试获取板块数据
    sectors = get_sector_data()
    
    if not sectors:
        print("⚠️  主接口失败，尝试备用方案...")
        sectors = get_fallback_data()
    
    if sectors:
        print(f"\n✅ 成功获取 {len(sectors)} 个板块数据")
        
        # 显示上涨前十
        print("\n🚀 今日上涨前十板块:")
        print("-" * 70)
        for i, sector in enumerate(sectors[:10], 1):
            change = sector["change"]
            name = sector["name"]
            leader = sector.get("leader", "")
            leader_change = sector.get("leader_change", 0)
            
            if leader:
                print(f"{i:2d}. {name:15} {change:>6.2f}%  领涨: {leader} ({leader_change:.2f}%)")
            else:
                print(f"{i:2d}. {name:15} {change:>6.2f}%")
        
        # 显示下跌前十
        print("\n📉 今日下跌前十板块:")
        print("-" * 70)
        for i, sector in enumerate(sectors[-10:], 1):
            change = sector["change"]
            name = sector["name"]
            print(f"{i:2d}. {name:15} {change:>6.2f}%")
        
        # 统计信息
        up_count = sum(1 for s in sectors if s["change"] > 0)
        down_count = sum(1 for s in sectors if s["change"] < 0)
        avg_change = sum(s["change"] for s in sectors) / len(sectors) if sectors else 0
        
        print(f"\n📈 板块统计: 上涨{up_count}个, 下跌{down_count}个, 平均涨跌{avg_change:.2f}%")
    
    else:
        print("\n❌ 无法获取板块数据")
        print("\n💡 请手动查看以下网站获取实时数据:")
        print("1. 东方财富板块排行: https://quote.eastmoney.com/center/boardlist.html")
        print("2. 同花顺板块热度: https://q.10jqka.com.cn/thshy/")
        print("3. 选股宝热门板块: https://xuangubao.cn/plate")
        
        print("\n🎯 根据近期市场，热门板块通常包括:")
        print("   🔥 上涨板块: AI算力、半导体、创新药、光伏新技术")
        print("   📉 下跌板块: 房地产、传统基建、部分消费电子")
    
    print("\n" + "=" * 70)
    print("📋 投资建议:")
    print("1. 关注资金持续流入的板块")
    print("2. 注意板块轮动节奏")
    print("3. 控制仓位，分散风险")
    print("4. 长期看好科技+消费主线")

if __name__ == "__main__":
    main()