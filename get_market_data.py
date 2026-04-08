#!/usr/bin/env python3
import requests
import json
from datetime import datetime

def get_stock_data():
    """获取A股主要指数数据"""
    indices = {
        '上证指数': 'sh000001',
        '深证成指': 'sz399001',
        '创业板指': 'sz399006',
        '沪深300': 'sh000300'
    }
    
    print("=== A股主要指数实时行情 ===")
    print(f"查询时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 50)
    
    for name, code in indices.items():
        try:
            # 使用新浪财经API
            url = f"https://hq.sinajs.cn/list={code}"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Referer': 'https://finance.sina.com.cn/'
            }
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                # 解析数据
                data = response.text
                # 格式: var hq_str_sz399001="深证成指,12345.67,12340.12,+5.55,+0.05%,12350.23,12330.45,123456789";
                if '="' in data:
                    content = data.split('="')[1].split('"')[0]
                    parts = content.split(',')
                    if len(parts) >= 6:
                        current = float(parts[1])  # 当前价
                        prev_close = float(parts[2])  # 昨收
                        change = current - prev_close
                        change_percent = (change / prev_close) * 100
                        
                        print(f"{name:10} {current:.2f} {change:+.2f} ({change_percent:+.2f}%)")
                    else:
                        print(f"{name:10} 数据解析失败")
                else:
                    print(f"{name:10} 数据格式错误")
            else:
                print(f"{name:10} 请求失败: {response.status_code}")
                
        except Exception as e:
            print(f"{name:10} 获取失败: {str(e)}")
    
    print("\n=== 重点关注板块 ===")
    print("1. 白银黄金板块")
    print("   - 相关股票: 山东黄金(600547)、中金黄金(600489)、银泰黄金(000975)")
    print("   - 国际金价对A股黄金股有直接影响")
    
    print("\n2. 白酒板块")
    print("   - 龙头股: 贵州茅台(600519)、五粮液(000858)、泸州老窖(000568)")
    print("   - 关注消费复苏和政策影响")
    
    print("\n=== 投资建议 ===")
    print("1. 白银黄金:")
    print("   - 关注国际金价走势和美元指数")
    print("   - 地缘政治风险可能推高避险需求")
    print("   - 美联储货币政策影响较大")
    
    print("\n2. 白酒:")
    print("   - 关注春节消费旺季表现")
    print("   - 高端白酒相对抗周期")
    print("   - 注意估值水平和政策风险")

if __name__ == "__main__":
    get_stock_data()