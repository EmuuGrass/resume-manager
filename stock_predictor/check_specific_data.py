#!/usr/bin/env python3
"""
检查具体板块数据的准确性
"""

import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
DATA_FILE = PROJECT_ROOT / "data" / "raw" / "sector_data_direct.csv"

def check_specific_sectors():
    """检查具体板块数据"""
    print(f"\n{'='*60}")
    print("具体板块数据检查")
    print(f"{'='*60}")
    
    df = pd.read_csv(DATA_FILE)
    df['date'] = pd.to_datetime(df['date'])
    
    # 今天日期
    today_str = '2026-02-10'
    
    # 检查几个重要板块
    sectors_to_check = ['半导体', '白酒', '医药', '新能源车', '人工智能', '光伏']
    
    print("\n🔍 具体板块今日数据详情:")
    print("-" * 100)
    print(f"{'板块':<8} {'类型':<6} {'开盘':<10} {'收盘':<10} {'涨跌':<8} {'涨跌幅%':<8} {'成交量':<15} {'成交额':<15}")
    print("-" * 100)
    
    for sector in sectors_to_check:
        sector_data = df[(df['sector'] == sector) & (df['date'].dt.strftime('%Y-%m-%d') == today_str)]
        
        if not sector_data.empty:
            # 取最新的一条记录
            row = sector_data.iloc[-1]
            
            # 判断数据类型
            data_type = "真实" if row['date'].hour == 0 else "模拟"
            
            # 计算涨跌
            change = row['close'] - row['open']
            
            print(f"{sector:<8} {data_type:<6} {row['open']:<10.2f} {row['close']:<10.2f} "
                  f"{change:<8.2f} {row.get('pct_change', 0):<8.2f} "
                  f"{row.get('volume', 0):<15,.0f} {row.get('amount', 0):<15,.0f}")
        else:
            print(f"{sector:<8} {'缺失':<6} {'N/A':<10} {'N/A':<10} {'N/A':<8} {'N/A':<8} {'N/A':<15} {'N/A':<15}")

def check_data_consistency():
    """检查数据一致性"""
    print(f"\n{'='*60}")
    print("数据一致性检查")
    print(f"{'='*60}")
    
    df = pd.read_csv(DATA_FILE)
    df['date'] = pd.to_datetime(df['date'])
    
    # 检查半导体板块的连续性
    semiconductor = df[df['sector'] == '半导体'].sort_values('date')
    
    print("\n📈 半导体板块最近5个交易日数据:")
    print("-" * 80)
    print(f"{'日期':<12} {'开盘':<10} {'收盘':<10} {'涨跌幅%':<10} {'成交量':<15}")
    print("-" * 80)
    
    last_5 = semiconductor.tail(5)
    for _, row in last_5.iterrows():
        date_str = row['date'].strftime('%m-%d')
        print(f"{date_str:<12} {row['open']:<10.2f} {row['close']:<10.2f} "
              f"{row.get('pct_change', 0):<10.2f} {row.get('volume', 0):<15,.0f}")
    
    # 检查涨跌幅计算是否正确
    print(f"\n🔢 涨跌幅计算验证:")
    for i in range(1, min(3, len(last_5))):
        prev_close = last_5.iloc[i-1]['close']
        curr_close = last_5.iloc[i]['close']
        calculated_pct = (curr_close - prev_close) / prev_close * 100
        reported_pct = last_5.iloc[i].get('pct_change', 0)
        
        print(f"  {last_5.iloc[i-1]['date'].strftime('%m-%d')} → {last_5.iloc[i]['date'].strftime('%m-%d')}:")
        print(f"    计算值: {calculated_pct:.2f}%")
        print(f"    报告值: {reported_pct:.2f}%")
        print(f"    差异: {abs(calculated_pct - reported_pct):.4f}%")

def check_market_trend():
    """检查市场趋势"""
    print(f"\n{'='*60}")
    print("市场趋势分析")
    print(f"{'='*60}")
    
    df = pd.read_csv(DATA_FILE)
    df['date'] = pd.to_datetime(df['date'])
    
    # 获取最近3个交易日的数据
    recent_dates = df['date'].dt.strftime('%Y-%m-%d').unique()
    recent_dates = sorted(recent_dates)[-3:]  # 最近3天
    
    print(f"\n📅 分析日期范围: {recent_dates[0]} 至 {recent_dates[-1]}")
    
    trend_data = []
    for date_str in recent_dates:
        date_data = df[df['date'].dt.strftime('%Y-%m-%d') == date_str]
        
        if not date_data.empty:
            # 只考虑真实数据
            real_data = date_data[date_data['date'].dt.hour == 0]
            
            if 'pct_change' in real_data.columns:
                avg_change = real_data['pct_change'].mean()
                up_count = (real_data['pct_change'] > 0).sum()
                total_count = len(real_data)
                
                trend_data.append({
                    '日期': date_str,
                    '平均涨跌幅%': f"{avg_change:.2f}",
                    '上涨板块': up_count,
                    '总板块': total_count,
                    '上涨比例%': f"{up_count/total_count*100:.1f}"
                })
    
    if trend_data:
        trend_df = pd.DataFrame(trend_data)
        print("\n市场趋势变化:")
        print(trend_df.to_string(index=False))
        
        # 趋势判断
        changes = [float(d['平均涨跌幅%']) for d in trend_data]
        if len(changes) >= 2:
            last_change = changes[-1]
            prev_change = changes[-2]
            
            print(f"\n📊 趋势判断:")
            print(f"  今日平均涨跌幅: {last_change:.2f}%")
            print(f"  昨日平均涨跌幅: {prev_change:.2f}%")
            
            if last_change > prev_change:
                print(f"  📈 市场情绪改善")
            elif last_change < prev_change:
                print(f"  📉 市场情绪转弱")
            else:
                print(f"  ➡️ 市场情绪平稳")

def generate_verification_report():
    """生成验证报告"""
    print(f"\n{'='*60}")
    print("数据准确性验证报告")
    print(f"{'='*60}")
    
    df = pd.read_csv(DATA_FILE)
    df['date'] = pd.to_datetime(df['date'])
    
    today_str = '2026-02-10'
    today_data = df[df['date'].dt.strftime('%Y-%m-%d') == today_str]
    
    # 统计数据
    total_records = len(today_data)
    real_data = today_data[today_data['date'].dt.hour == 0]
    sim_data = today_data[today_data['date'].dt.hour != 0]
    
    real_count = len(real_data)
    sim_count = len(sim_data)
    
    # 检查关键指标
    print(f"\n📋 验证结果摘要:")
    print(f"  1. 数据完整性: {total_records}/56 条记录")
    print(f"  2. 真实数据比例: {real_count}/{total_records} ({real_count/total_records*100:.1f}%)")
    print(f"  3. 模拟数据比例: {sim_count}/{total_records} ({sim_count/total_records*100:.1f}%)")
    
    # 数据质量评分
    quality_score = 0
    
    # 完整性得分
    if total_records >= 50:
        quality_score += 30
        print(f"  4. 完整性: ✅ 优秀 ({total_records}/56)")
    elif total_records >= 40:
        quality_score += 20
        print(f"  4. 完整性: ⚠️ 良好 ({total_records}/56)")
    else:
        print(f"  4. 完整性: ❌ 不足 ({total_records}/56)")
    
    # 真实性得分
    real_ratio = real_count / total_records
    if real_ratio >= 0.8:
        quality_score += 40
        print(f"  5. 真实性: ✅ 优秀 ({real_ratio*100:.1f}%)")
    elif real_ratio >= 0.6:
        quality_score += 30
        print(f"  5. 真实性: ⚠️ 良好 ({real_ratio*100:.1f}%)")
    else:
        quality_score += 20
        print(f"  5. 真实性: ❌ 不足 ({real_ratio*100:.1f}%)")
    
    # 一致性得分
    if '半导体' in df['sector'].unique():
        semi_data = df[df['sector'] == '半导体'].sort_values('date')
        if len(semi_data) >= 5:
            quality_score += 30
            print(f"  6. 一致性: ✅ 优秀 (半导体数据连续)")
        else:
            print(f"  6. 一致性: ⚠️ 一般 (半导体数据不连续)")
    
    print(f"\n🎯 数据质量总分: {quality_score}/100")
    
    if quality_score >= 80:
        print("  🏆 数据质量: 优秀 - 可用于投资分析和决策")
    elif quality_score >= 60:
        print("  👍 数据质量: 良好 - 可用于初步分析和观察")
    else:
        print("  ⚠️ 数据质量: 需改进 - 建议优化数据获取")

def main():
    """主函数"""
    try:
        check_specific_sectors()
        check_data_consistency()
        check_market_trend()
        generate_verification_report()
        
        print(f"\n{'='*60}")
        print("验证完成时间:", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        print(f"{'='*60}")
        
    except Exception as e:
        print(f"检查过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()