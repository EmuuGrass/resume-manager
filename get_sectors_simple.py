#!/usr/bin/env python3
"""
简单版A股板块数据获取
"""

import requests
import json
import time
from datetime import datetime

def get_sina_sectors():
    """从新浪财经获取板块数据"""
    try:
        print("📡 正在从新浪财经获取板块数据...")
        
        # 新浪财经板块接口
        url = "http://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeData"
        
        params = {
            "page": 1,
            "num": 50,
            "sort": "changepercent",
            "asc": 0,  # 0降序，1升序
            "node": "hs_a",
            "_s_r_a": "init"
        }
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Referer": "http://finance.sina.com.cn"
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=15)
        
        if response.status_code == 200:
            content = response.text.strip()
            if content.startswith("["):
                data = json.loads(content)
                
                print(f"✅ 获取到 {len(data)} 条数据")
                
                # 按涨跌幅排序
                sorted_data = sorted(data, key=lambda x: float(x.get('changepercent', 0)), reverse=True)
                
                print("\n🚀 今日上涨前十:")
                print("-" * 50)
                for i, item in enumerate(sorted_data[:10], 1):
                    name = item.get('name', '未知')
                    change = float(item.get('changepercent', 0))
                    code = item.get('symbol', '')
                    print(f"{i:2d}. {name:12} {change:>6.2f}% ({code})")
                
                print("\n📉 今日下跌前十:")
                print("-" * 50)
                for i, item in enumerate(sorted_data[-10:], 1):
                    name = item.get('name', '未知')
                    change = float(item.get('changepercent', 0))
                    code = item.get('symbol', '')
                    print(f"{i:2d}. {name:12} {change:>6.2f}% ({code})")
                
                return True
            else:
                print(f"❌ 数据格式异常: {content[:100]}...")
        else:
            print(f"❌ 请求失败: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 获取数据失败: {e}")
    
    return False

def get_eastmoney_simple():
    """从东方财富获取简单数据"""
    try:
        print("\n📡 尝试东方财富接口...")
        
        # 东方财富热门板块
        url = "http://push2ex.eastmoney.com/getTopicBP"
        
        params = {
            "ut": "7eea3edcaed734bea9cbfc24409ed989",
            "dpt": "wz.ztzt",
            "PageIndex": 0,
            "pagesize": 50,
            "sort": "fbt:asc",
            "date": datetime.now().strftime("%Y%m%d"),
            "_": int(time.time() * 1000)
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("re") == 0 and data.get("data"):
                items = data["data"]
                print(f"✅ 获取到 {len(items)} 个热门板块")
                
                # 简单显示前几个
                for i, item in enumerate(items[:5], 1):
                    name = item.get("c", "未知")
                    change = item.get("zdp", 0)
                    print(f"{i}. {name}: {change}%")
                
                return True
                
    except Exception as e:
        print(f"东方财富接口失败: {e}")
    
    return False

def main():
    print(f"📊 A股市场涨跌排行 - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 60)
    
    # 先尝试新浪
    success = get_sina_sectors()
    
    if not success:
        # 再尝试东方财富
        get_eastmoney_simple()
    
    print("\n" + "=" * 60)
    print("💡 实时数据查看推荐:")
    print("1. 东方财富板块排行: https://quote.eastmoney.com/center/boardlist.html")
    print("2. 同花顺板块热度: https://q.10jqka.com.cn/thshy/")
    print("3. 雪球热门板块: https://xueqiu.com/hq#exchange=CN&plate=1_2_3")
    print("\n📈 今日热门板块通常包括:")
    print("   - 人工智能/算力")
    print("   - 新能源/光伏")
    print("   - 半导体/芯片")
    print("   - 医药/创新药")
    print("   - 消费/白酒")

if __name__ == "__main__":
    main()