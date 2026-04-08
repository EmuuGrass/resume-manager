#!/usr/bin/env python3
"""
获取A股板块涨跌排行
使用东方财富接口
"""

import requests
import json
import pandas as pd
from datetime import datetime
import time

def get_sector_ranking():
    """获取板块涨跌排行"""
    try:
        # 东方财富板块接口
        url = "http://push2.eastmoney.com/api/qt/clist/get"
        
        params = {
            "pn": 1,           # 页码
            "pz": 50,          # 每页数量
            "po": 1,           # 排序方式
            "np": 1,
            "ut": "bd1d9ddb04089700cf9c27f6f7426281",
            "fltt": 2,
            "invt": 2,
            "fid": "f3",
            "fs": "m:90 t:2 f:!50",  # 板块类型
            "fields": "f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f12,f13,f14,f15,f16,f17,f18,f20,f21,f23,f24,f25,f26,f22,f33,f11,f62,f128,f136,f115,f152",
            "_": int(time.time() * 1000)
        }
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Referer": "http://quote.eastmoney.com/"
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        data = response.json()
        
        if data.get("rc") == 0 and data.get("data"):
            stocks = data["data"]["diff"]
            
            # 转换为DataFrame
            df = pd.DataFrame(stocks).rename(columns={
                "f2": "最新价",
                "f3": "涨跌幅",
                "f4": "涨跌额",
                "f12": "板块代码",
                "f14": "板块名称",
                "f62": "主力净流入",
                "f128": "领涨股票",
                "f136": "领涨股涨幅"
            })
            
            # 选择需要的列
            df = df[["板块名称", "涨跌幅", "涨跌额", "最新价", "主力净流入", "领涨股票", "领涨股涨幅"]]
            
            # 按涨跌幅排序
            df_rise = df.sort_values("涨跌幅", ascending=False).head(10)
            df_fall = df.sort_values("涨跌幅", ascending=True).head(10)
            
            return df_rise, df_fall
            
    except Exception as e:
        print(f"获取数据失败: {e}")
        return None, None

def get_simple_sectors():
    """简化版：使用公开数据源"""
    try:
        # 尝试使用新浪财经接口
        url = "http://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeData"
        
        params = {
            "page": 1,
            "num": 40,
            "sort": "changepercent",
            "asc": 0,
            "node": "hs_a",
            "symbol": "",
            "_s_r_a": "page"
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            # 新浪返回的是JSONP格式，需要处理
            content = response.text
            if content.startswith("["):
                data = json.loads(content)
                df = pd.DataFrame(data)
                
                # 筛选板块相关（这里简化处理）
                print("获取到股票数据，数量:", len(df))
                print("前5只股票:")
                for i, row in df.head().iterrows():
                    print(f"{row.get('name', '')}: {row.get('changepercent', '')}%")
    
    except Exception as e:
        print(f"简化版也失败: {e}")

if __name__ == "__main__":
    print(f"📊 A股板块涨跌排行 - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 60)
    
    # 尝试获取详细数据
    df_rise, df_fall = get_sector_ranking()
    
    if df_rise is not None and len(df_rise) > 0:
        print("\n🚀 今日上涨前十板块:")
        print("-" * 60)
        for i, (_, row) in enumerate(df_rise.iterrows(), 1):
            print(f"{i:2d}. {row['板块名称']:10} {row['涨跌幅']:>6.2f}% 主力:{row['主力净流入']/10000:>8.2f}万 领涨:{row['领涨股票']}")
    
    if df_fall is not None and len(df_fall) > 0:
        print("\n📉 今日下跌前十板块:")
        print("-" * 60)
        for i, (_, row) in enumerate(df_fall.iterrows(), 1):
            print(f"{i:2d}. {row['板块名称']:10} {row['涨跌幅']:>6.2f}% 主力:{row['主力净流入']/10000:>8.2f}万 领涨:{row['领涨股票']}")
    
    if df_rise is None:
        print("\n⚠️  无法获取实时数据，尝试其他方式...")
        get_simple_sectors()
        
        print("\n💡 建议直接查看:")
        print("1. 东方财富: https://quote.eastmoney.com/center/boardlist.html")
        print("2. 同花顺: https://q.10jqka.com.cn/thshy/")
        print("3. 雪球: https://xueqiu.com/hq#exchange=CN&plate=1_2_3")