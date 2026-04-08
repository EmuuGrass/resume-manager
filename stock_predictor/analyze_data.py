#!/usr/bin/env python3
"""
分析获取的股票数据并生成简单报告
"""

import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).parent
DATA_FILE = PROJECT_ROOT / "data" / "raw" / "sector_data_direct.csv"

def load_and_analyze_data():
    """加载并分析数据"""
    print(f"\n{'='*60}")
    print("股票板块数据分析报告")
    print(f"{'='*60}")
    
    if not DATA_FILE.exists():
        print(f"数据文件不存在: {DATA_FILE}")
        print("请先运行 data/fetch_direct.py 获取数据")
        return
    
    # 加载数据
    df = pd.read_csv(DATA_FILE)
    print(f"数据加载成功: {len(df)} 条记录")
    print(f"板块数量: {df['sector'].nunique()}")
    print(f"日期范围: {df['date'].min()} 至 {df['date'].max()}")
    
    # 转换日期
    df['date'] = pd.to_datetime(df['date'])
    
    # 分析每个板块
    print(f"\n{'='*60}")
    print("各板块表现分析")
    print(f"{'='*60}")
    
    sector_stats = []
    for sector in df['sector'].unique():
        sector_df = df[df['sector'] == sector].copy()
        sector_df = sector_df.sort_values('date')
        
        if len(sector_df) < 2:
            continue
        
        # 计算统计指标
        start_price = sector_df.iloc[0]['close']
        end_price = sector_df.iloc[-1]['close']
        total_return = (end_price - start_price) / start_price * 100
        
        avg_daily_return = sector_df['pct_change'].mean()
        volatility = sector_df['pct_change'].std()
        
        # 上涨天数比例
        up_days = (sector_df['pct_change'] > 0).sum()
        up_ratio = up_days / len(sector_df) * 100
        
        sector_stats.append({
            '板块': sector,
            '起始价': round(start_price, 2),
            '当前价': round(end_price, 2),
            '总涨幅%': round(total_return, 2),
            '日均涨幅%': round(avg_daily_return, 2),
            '波动率%': round(volatility, 2),
            '上涨天数%': round(up_ratio, 1),
            '数据天数': len(sector_df)
        })
    
    # 转换为DataFrame并排序
    stats_df = pd.DataFrame(sector_stats)
    
    # 按总涨幅排序
    stats_df = stats_df.sort_values('总涨幅%', ascending=False)
    
    print("\n📈 涨幅排名前10:")
    print(stats_df.head(10).to_string(index=False))
    
    print("\n📉 跌幅排名前10:")
    print(stats_df.tail(10).to_string(index=False))
    
    # 板块分类分析
    print(f"\n{'='*60}")
    print("板块分类表现")
    print(f"{'='*60}")
    
    # 定义板块分类
    sector_categories = {
        '科技': ['半导体', '芯片', '软件', '通信设备', '人工智能', '电子'],
        '消费': ['白酒', '食品饮料', '家电', '医药', '医疗器械'],
        '周期': ['煤炭', '钢铁', '有色金属', '化工', '建材'],
        '金融': ['银行', '保险', '证券', '地产'],
        '新能源': ['光伏', '锂电池', '储能', '风电', '新能源车'],
        '制造': ['汽车', '机械', '军工']
    }
    
    category_stats = []
    for category, sectors in sector_categories.items():
        # 找出实际存在的板块
        existing_sectors = [s for s in sectors if s in df['sector'].unique()]
        if not existing_sectors:
            continue
        
        category_df = df[df['sector'].isin(existing_sectors)]
        avg_return = category_df.groupby('sector')['pct_change'].mean().mean()
        avg_volatility = category_df.groupby('sector')['pct_change'].std().mean()
        
        category_stats.append({
            '分类': category,
            '板块数': len(existing_sectors),
            '平均日涨幅%': round(avg_return, 3),
            '平均波动率%': round(avg_volatility, 3)
        })
    
    if category_stats:
        category_df = pd.DataFrame(category_stats)
        category_df = category_df.sort_values('平均日涨幅%', ascending=False)
        print(category_df.to_string(index=False))
    
    # 近期表现分析（最近5个交易日）
    print(f"\n{'='*60}")
    print("近期表现（最近5个交易日）")
    print(f"{'='*60}")
    
    latest_date = df['date'].max()
    recent_days = 5
    start_date = latest_date - pd.Timedelta(days=recent_days*2)  # 考虑周末
    
    recent_df = df[df['date'] > start_date]
    
    if not recent_df.empty:
        # 按板块计算近期涨幅
        recent_stats = []
        for sector in recent_df['sector'].unique():
            sector_recent = recent_df[recent_df['sector'] == sector].sort_values('date')
            if len(sector_recent) >= 2:
                start_price = sector_recent.iloc[0]['close']
                end_price = sector_recent.iloc[-1]['close']
                recent_return = (end_price - start_price) / start_price * 100
                
                recent_stats.append({
                    '板块': sector,
                    '近期涨幅%': round(recent_return, 2),
                    '交易天数': len(sector_recent)
                })
        
        if recent_stats:
            recent_stats_df = pd.DataFrame(recent_stats)
            recent_stats_df = recent_stats_df.sort_values('近期涨幅%', ascending=False)
            
            print("\n🔥 近期强势板块（涨幅前10）:")
            print(recent_stats_df.head(10).to_string(index=False))
            
            print("\n❄️ 近期弱势板块（跌幅前10）:")
            print(recent_stats_df.tail(10).to_string(index=False))
    
    # 生成简单建议
    print(f"\n{'='*60}")
    print("投资建议")
    print(f"{'='*60}")
    
    if 'stats_df' in locals() and not stats_df.empty:
        # 找出表现最好的板块
        top_sectors = stats_df.head(3)
        bottom_sectors = stats_df.tail(3)
        
        print("\n🎯 关注板块（综合表现好）:")
        for _, row in top_sectors.iterrows():
            print(f"  • {row['板块']}: 总涨幅{row['总涨幅%']}%，波动率{row['波动率%']}%，上涨天数{row['上涨天数%']}%")
        
        print("\n⚠️ 谨慎板块（表现较弱）:")
        for _, row in bottom_sectors.iterrows():
            print(f"  • {row['板块']}: 总涨幅{row['总涨幅%']}%，波动率{row['波动率%']}%，上涨天数{row['上涨天数%']}%")
        
        print("\n💡 建议:")
        print("  1. 关注近期强势且波动适中的板块")
        print("  2. 避免追高波动过大的板块")
        print("  3. 结合基本面和技术面综合分析")
        print("  4. 注意控制仓位和风险")
    
    # 数据质量检查
    print(f"\n{'='*60}")
    print("数据质量检查")
    print(f"{'='*60}")
    
    missing_data = df.isnull().sum()
    if missing_data.sum() > 0:
        print("⚠️ 存在缺失数据:")
        for col, count in missing_data.items():
            if count > 0:
                print(f"  • {col}: {count} 条缺失")
    else:
        print("✅ 数据完整，无缺失值")
    
    # 检查异常值
    outlier_count = (abs(df['pct_change']) > 20).sum()
    if outlier_count > 0:
        print(f"⚠️ 发现 {outlier_count} 条异常涨跌幅（>20%）")
    
    print(f"\n{'='*60}")
    print("分析完成")
    print(f"{'='*60}")
    print(f"分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"数据文件: {DATA_FILE}")
    print(f"记录条数: {len(df)}")

def main():
    try:
        load_and_analyze_data()
    except Exception as e:
        print(f"分析过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()