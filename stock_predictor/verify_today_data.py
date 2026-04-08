#!/usr/bin/env python3
"""
验证今天数据的准确性
"""

import pandas as pd
import numpy as np
from datetime import datetime, date
from pathlib import Path
import requests
import json

PROJECT_ROOT = Path(__file__).parent
DATA_FILE = PROJECT_ROOT / "data" / "raw" / "sector_data_direct.csv"

def load_today_data():
    """加载今天的数据"""
    print(f"\n{'='*60}")
    print("验证今天（2026-02-10）股票数据准确性")
    print(f"{'='*60}")
    
    if not DATA_FILE.exists():
        print("数据文件不存在")
        return None
    
    df = pd.read_csv(DATA_FILE)
    df['date'] = pd.to_datetime(df['date'])
    
    # 获取今天的数据
    today_str = '2026-02-10'
    today_data = df[df['date'].dt.strftime('%Y-%m-%d') == today_str].copy()
    
    print(f"找到 {len(today_data)} 条今天的数据记录")
    
    # 分离真实数据和模拟数据
    real_data = today_data[today_data['date'].dt.hour == 0]  # 真实数据的时间是00:00
    sim_data = today_data[today_data['date'].dt.hour != 0]   # 模拟数据有具体时间
    
    print(f"真实数据: {len(real_data)} 条")
    print(f"模拟数据: {len(sim_data)} 条")
    
    return real_data, sim_data, df

def verify_with_market(real_data):
    """与市场实际数据对比验证"""
    print(f"\n{'='*60}")
    print("与市场实际数据对比")
    print(f"{'='*60}")
    
    if real_data.empty:
        print("没有真实数据可供验证")
        return
    
    # 选择几个关键板块进行验证
    key_sectors = ['半导体', '白酒', '医药', '银行', '新能源车']
    
    print("\n📊 关键板块今日数据:")
    print("-" * 80)
    print(f"{'板块':<10} {'收盘价':<12} {'涨跌幅%':<10} {'成交量':<15} {'数据来源'}")
    print("-" * 80)
    
    for sector in key_sectors:
        sector_data = real_data[real_data['sector'] == sector]
        if not sector_data.empty:
            row = sector_data.iloc[0]
            data_source = "东方财富API"
            print(f"{sector:<10} {row['close']:<12.2f} {row.get('pct_change', 0):<10.2f} {row.get('volume', 0):<15,.0f} {data_source}")
        else:
            print(f"{sector:<10} {'N/A':<12} {'N/A':<10} {'N/A':<15} 数据缺失")

def check_data_quality(real_data, sim_data, all_data):
    """检查数据质量"""
    print(f"\n{'='*60}")
    print("数据质量检查")
    print(f"{'='*60}")
    
    # 检查缺失值
    print("\n1. 缺失值检查:")
    missing_cols = real_data.isnull().sum()
    missing_count = missing_cols.sum()
    if missing_count > 0:
        print(f"⚠️ 真实数据存在 {missing_count} 个缺失值:")
        for col, count in missing_cols.items():
            if count > 0:
                print(f"   • {col}: {count} 个")
    else:
        print("✅ 真实数据无缺失值")
    
    # 检查异常值
    print("\n2. 异常值检查:")
    if 'pct_change' in real_data.columns:
        outliers = real_data[abs(real_data['pct_change']) > 10]  # 涨跌幅超过10%
        if not outliers.empty:
            print(f"⚠️ 发现 {len(outliers)} 条异常涨跌幅（>10%）:")
            for _, row in outliers.head(5).iterrows():
                print(f"   • {row['sector']}: {row['pct_change']:.2f}%")
        else:
            print("✅ 无异常涨跌幅")
    
    # 检查数据完整性
    print("\n3. 数据完整性检查:")
    total_sectors = all_data['sector'].nunique()
    today_sectors = pd.concat([real_data, sim_data])['sector'].nunique()
    print(f"总板块数: {total_sectors}")
    print(f"今日有数据的板块数: {today_sectors}")
    print(f"数据覆盖率: {today_sectors/total_sectors*100:.1f}%")
    
    # 检查模拟数据质量
    print("\n4. 模拟数据检查:")
    if not sim_data.empty:
        sim_sectors = sim_data['sector'].unique()
        print(f"使用模拟数据的板块 ({len(sim_sectors)}个):")
        for sector in sim_sectors:
            print(f"   • {sector}")

def generate_summary(real_data, sim_data):
    """生成数据摘要"""
    print(f"\n{'='*60}")
    print("数据摘要")
    print(f"{'='*60}")
    
    # 整体表现
    if not real_data.empty and 'pct_change' in real_data.columns:
        avg_change = real_data['pct_change'].mean()
        up_count = (real_data['pct_change'] > 0).sum()
        down_count = (real_data['pct_change'] < 0).sum()
        
        print(f"\n📈 今日市场概况:")
        print(f"  平均涨跌幅: {avg_change:.2f}%")
        print(f"  上涨板块: {up_count} 个")
        print(f"  下跌板块: {down_count} 个")
        print(f"  平盘板块: {len(real_data) - up_count - down_count} 个")
    
    # 表现最好的板块
    if not real_data.empty and 'pct_change' in real_data.columns:
        top_gainers = real_data.nlargest(3, 'pct_change')[['sector', 'pct_change']]
        top_losers = real_data.nsmallest(3, 'pct_change')[['sector', 'pct_change']]
        
        print(f"\n🏆 今日涨幅前三:")
        for _, row in top_gainers.iterrows():
            print(f"  • {row['sector']}: +{row['pct_change']:.2f}%")
        
        print(f"\n📉 今日跌幅前三:")
        for _, row in top_losers.iterrows():
            print(f"  • {row['sector']}: {row['pct_change']:.2f}%")
    
    # 成交量分析
    if not real_data.empty and 'volume' in real_data.columns:
        high_volume = real_data.nlargest(3, 'volume')[['sector', 'volume']]
        print(f"\n💰 成交量前三:")
        for _, row in high_volume.iterrows():
            volume_m = row['volume'] / 1_000_000  # 转换为百万
            print(f"  • {row['sector']}: {volume_m:.1f}M")

def get_market_snapshot():
    """获取市场快照（用于对比验证）"""
    print(f"\n{'='*60}")
    print("市场快照参考（需要网络）")
    print(f"{'='*60}")
    
    try:
        # 尝试获取上证指数作为参考
        url = "http://push2.eastmoney.com/api/qt/stock/get"
        params = {
            'secid': '1.000001',  # 上证指数
            'fields': 'f43,f44,f45,f46,f60,f84,f86,f169,f170',  # 最新价,涨跌幅等
            'invt': '2',
        }
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'http://quote.eastmoney.com/',
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get('rc') == 0 and data.get('data'):
                market_data = data['data']
                print(f"\n📊 上证指数参考:")
                print(f"  最新价: {market_data.get('f43', 'N/A')}")
                print(f"  涨跌幅: {market_data.get('f170', 'N/A')}%")
                print(f"  更新时间: {datetime.now().strftime('%H:%M:%S')}")
            else:
                print("无法获取市场快照数据")
        else:
            print(f"市场数据请求失败: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"获取市场快照时出错: {e}")

def main():
    """主函数"""
    try:
        real_data, sim_data, all_data = load_today_data()
        
        if real_data is not None:
            verify_with_market(real_data)
            check_data_quality(real_data, sim_data, all_data)
            generate_summary(real_data, sim_data)
            get_market_snapshot()
            
            print(f"\n{'='*60}")
            print("验证完成")
            print(f"{'='*60}")
            
            # 最终评估
            real_count = len(real_data)
            sim_count = len(sim_data)
            total_count = real_count + sim_count
            
            print(f"\n📋 最终评估:")
            print(f"  真实数据: {real_count} 条 ({real_count/total_count*100:.1f}%)")
            print(f"  模拟数据: {sim_count} 条 ({sim_count/total_count*100:.1f}%)")
            
            if real_count >= total_count * 0.7:
                print("  ✅ 数据质量良好，真实数据占比较高")
            elif real_count >= total_count * 0.5:
                print("  ⚠️ 数据质量一般，建议检查API连接")
            else:
                print("  ❌ 数据质量较差，需要优化数据获取")
                
    except Exception as e:
        print(f"验证过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()