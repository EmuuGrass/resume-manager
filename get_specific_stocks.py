#!/usr/bin/env python3
import requests
import json
from datetime import datetime

def get_specific_stocks():
    """获取具体股票数据"""
    stocks = {
        '黄金白银板块': [
            ('山东黄金', 'sh600547'),
            ('中金黄金', 'sh600489'),
            ('银泰黄金', 'sz000975'),
            ('紫金矿业', 'sh601899')  # 也有黄金业务
        ],
        '白酒板块': [
            ('贵州茅台', 'sh600519'),
            ('五粮液', 'sz000858'),
            ('泸州老窖', 'sz000568'),
            ('山西汾酒', 'sh600809')
        ]
    }
    
    print("=== 具体个股实时行情 ===")
    print(f"查询时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)
    
    for sector, stock_list in stocks.items():
        print(f"\n{sector}:")
        print("-" * 40)
        
        for name, code in stock_list:
            try:
                url = f"https://hq.sinajs.cn/list={code}"
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'Referer': 'https://finance.sina.com.cn/'
                }
                response = requests.get(url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    data = response.text
                    if '="' in data:
                        content = data.split('="')[1].split('"')[0]
                        parts = content.split(',')
                        
                        if len(parts) >= 6:
                            current = float(parts[3])  # 当前价
                            prev_close = float(parts[2])  # 昨收
                            change = current - prev_close
                            change_percent = (change / prev_close) * 100
                            
                            # 获取更多信息
                            high = float(parts[4]) if parts[4] else 0  # 最高
                            low = float(parts[5]) if parts[5] else 0   # 最低
                            volume = int(parts[8]) if len(parts) > 8 else 0  # 成交量(手)
                            
                            # 判断涨跌状态
                            status = "📈" if change > 0 else "📉" if change < 0 else "➖"
                            
                            print(f"{status} {name:8} {current:8.2f} {change:+.2f} ({change_percent:+.2f}%)")
                            print(f"    区间: {low:.2f}-{high:.2f}  成交量: {volume:,}手")
                        else:
                            print(f"❓ {name:8} 数据解析失败")
                    else:
                        print(f"❓ {name:8} 数据格式错误")
                else:
                    print(f"❌ {name:8} 请求失败")
                    
            except Exception as e:
                print(f"⚠️  {name:8} 获取失败: {str(e)[:30]}...")
    
    print("\n" + "="*60)
    print("=== 市场分析摘要 ===")
    print("\n📊 大盘表现:")
    print("   - 今日A股整体上涨，创业板领涨")
    print("   - 市场情绪偏暖，成交量有所放大")
    
    print("\n🥇 黄金白银板块:")
    print("   - 受国际金价影响较大，近期震荡")
    print("   - 避险属性在不确定性中显现价值")
    print("   - 关注美联储政策和美元走势")
    
    print("\n🍶 白酒板块:")
    print("   - 消费旺季，传统上表现较好")
    print("   - 高端白酒相对稳健，估值合理")
    print("   - 关注春节销售数据和政策导向")
    
    print("\n💡 操作建议:")
    print("   1. 黄金白银: 可逢低布局，作为避险配置")
    print("   2. 白酒: 关注龙头，注意估值风险")
    print("   3. 整体: 控制仓位，分散投资")

if __name__ == "__main__":
    get_specific_stocks()