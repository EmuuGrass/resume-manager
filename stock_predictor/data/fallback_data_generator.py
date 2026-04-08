#!/usr/bin/env python3
"""
生成模拟股票板块数据 - 用于在无法获取真实数据时的备选方案
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import random

# 设置随机种子以便复现
np.random.seed(42)
random.seed(42)

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 定义板块列表
SECTORS = [
    # 科技
    '半导体', '国产芯片', '人工智能', '国产软件', '5G概念',
    
    # 消费
    '白酒', '食品饮料', '家用电器', '医药制造', '医疗器械',
    
    # 周期
    '煤炭行业', '钢铁行业', '有色金属', '化工行业', '水泥建材',
    
    # 金融
    '银行', '保险', '券商概念', '房地产开发',
    
    # 新能源
    '光伏设备', '锂电池', '储能', '风电设备', '新能源车',
    
    # 制造
    '汽车整车', '专用设备', '航天航空', '电子元件',
]

def generate_synthetic_data(sector_name, days=30):
    """
    为特定板块生成合成数据
    """
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days-1)
    
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    # 过滤掉周末
    dates = [d for d in dates if d.weekday() < 5]  # 0-4 是周一到周五
    
    n_days = len(dates)
    
    if n_days == 0:
        return pd.DataFrame()
    
    # 为每个板块设定不同的基准价格和波动性
    base_price = random.uniform(1000, 5000)  # 基准指数值
    volatility = random.uniform(0.01, 0.05)  # 波动率
    
    # 生成价格序列（使用几何布朗运动模型）
    returns = np.random.normal(0, volatility, n_days)
    # 添加一些趋势成分使数据更真实
    trend = np.linspace(-0.02, 0.03, n_days)  # 微小的趋势
    returns = returns + trend
    
    prices = [base_price]
    for r in returns[1:]:
        new_price = prices[-1] * (1 + r)
        prices.append(new_price)
    
    # 创建DataFrame
    df = pd.DataFrame({
        'date': dates,
        'open': prices[:-1] if len(prices) > len(dates) else prices,
        'high': [p * random.uniform(1.005, 1.03) for p in (prices[:-1] if len(prices) > len(dates) else prices)],
        'low': [p * random.uniform(0.97, 0.995) for p in (prices[:-1] if len(prices) > len(dates) else prices)],
        'close': prices[:-1] if len(prices) > len(dates) else prices,
        'volume': [random.randint(1000000, 10000000) for _ in range(len(dates))],
        'amount': [random.randint(100000000, 1000000000) for _ in range(len(dates))],
        'sector': sector_name
    })
    
    # 如果长度不匹配（由于周末过滤），调整数据
    if len(df) != len(dates):
        df = df.iloc[:len(dates)].copy()
        df['date'] = dates
    
    # 计算涨跌幅
    df['pct_change'] = df['close'].pct_change() * 100
    df.loc[0, 'pct_change'] = 0.0  # 第一天涨幅设为0
    
    # 确保数值列是正确的数据类型
    numeric_cols = ['open', 'high', 'low', 'close', 'volume', 'amount', 'pct_change']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    return df

def generate_all_sectors_data(days=30):
    """
    为所有板块生成数据
    """
    print(f"正在生成 {len(SECTORS)} 个板块的模拟数据，时间跨度: {days} 天")
    
    all_data = []
    for i, sector in enumerate(SECTORS, 1):
        print(f"  [{i}/{len(SECTORS)}] 生成 {sector} 数据...")
        sector_data = generate_synthetic_data(sector, days)
        if not sector_data.empty:
            all_data.append(sector_data)
    
    if all_data:
        combined_df = pd.concat(all_data, ignore_index=True)
        return combined_df
    else:
        print("未能生成任何数据")
        return pd.DataFrame()

def save_data(df, filename='sector_data_fallback.csv'):
    """
    保存数据
    """
    filepath = DATA_DIR / filename
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    print(f"\n数据已保存到: {filepath}")
    print(f"总记录数: {len(df)}")
    print(f"板块数量: {df['sector'].nunique()}")
    print(f"日期范围: {df['date'].min()} 至 {df['date'].max()}")
    
    # 保存统计数据
    stats = df.groupby('sector').agg({
        'date': ['min', 'max', 'count']
    }).reset_index()
    stats.columns = ['sector', 'start_date', 'end_date', 'records']
    stats_file = DATA_DIR / 'data_stats_fallback.csv'
    stats.to_csv(stats_file, index=False, encoding='utf-8-sig')
    print(f"统计数据已保存到: {stats_file}")

def main():
    print("="*60)
    print("股票板块模拟数据生成器")
    print("="*60)
    print("当真实数据源不可用时，此工具可生成模拟数据供训练使用")
    print("="*60)
    
    # 生成最近30天的数据
    df = generate_all_sectors_data(days=30)
    
    if not df.empty:
        save_data(df)
        
        print(f"\n✓ 模拟数据生成成功!")
        print(f"  - 可用于训练模型: python train_simple.py --data {DATA_DIR}/sector_data_fallback.csv")
        print(f"  - 数据格式与真实数据兼容")
        print(f"  - 包含合理的波动性和趋势")
    else:
        print("\n✗ 模拟数据生成失败")

if __name__ == '__main__':
    main()