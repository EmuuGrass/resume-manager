#!/usr/bin/env python3
"""
回测脚本 - 极简版
"""
import argparse
import sys
from pathlib import Path
import pandas as pd
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))

from data.fetcher import DataFetcher, DATA_DIR, MODELS_DIR, RESULTS_DIR
from features.technical import FeaturePipeline, FEATURE_COLUMNS


def load_model(path):
    """加载模型"""
    import pickle
    with open(path, 'rb') as f:
        data = pickle.load(f)
    return data['trees']


def predict_with_tree(x, tree):
    """单棵树预测"""
    if tree.get('leaf', False):
        return tree['prediction']
    if x[tree['feature']] <= tree['threshold']:
        return predict_with_tree(x, tree['left'])
    return predict_with_tree(x, tree['right'])


def predict(X, trees):
    """预测概率"""
    return np.array([np.mean([predict_with_tree(x, tree) for tree in trees]) for x in X])


def backtest(df, features_df, trees, initial_capital=1000000):
    """简单回测"""
    available_cols = [c for c in FEATURE_COLUMNS if c in features_df.columns]
    
    capital = initial_capital
    positions = {}  # {sector: {'shares': x, 'cost': y}}
    daily_values = []
    
    dates = sorted(features_df['date'].unique())
    
    for date in dates:
        day_data = features_df[features_df['date'] == date]
        
        # 生成预测
        predictions = []
        for _, row in day_data.iterrows():
            sector = row['sector']
            X = row[available_cols].values.reshape(1, -1).astype(float)
            X = np.where(np.isfinite(X), X, 0)
            prob = predict(X, trees)[0]
            predictions.append((sector, prob, row['close']))
        
        # 选择Top 3做多
        predictions.sort(key=lambda x: x[1], reverse=True)
        top_sectors = [p[0] for p in predictions[:3]]
        
        # 卖出不在top中的
        for sector in list(positions.keys()):
            if sector not in top_sectors:
                day_price = day_data[day_data['sector'] == sector]['close'].values
                if len(day_price) > 0:
                    capital += positions[sector]['shares'] * day_price[0]
                    del positions[sector]
        
        # 买入新的
        invest_per_sector = capital * 0.3
        for sector, prob, price in predictions[:3]:
            if sector not in positions and invest_per_sector <= capital:
                shares = invest_per_sector / price
                positions[sector] = {'shares': shares, 'cost': price}
                capital -= invest_per_sector
        
        # 计算当日市值
        position_value = 0
        for sector, pos in positions.items():
            day_price = day_data[day_data['sector'] == sector]['close'].values
            if len(day_price) > 0:
                position_value += pos['shares'] * day_price[0]
        
        total_value = capital + position_value
        daily_values.append({'date': date, 'value': total_value})
    
    return pd.DataFrame(daily_values)


def main():
    parser = argparse.ArgumentParser(description='回测验证')
    parser.add_argument('--model', type=str, default=f'{MODELS_DIR}/model.pkl')
    parser.add_argument('--start', type=str, default='20240101')
    parser.add_argument('--end', type=str, default='20241231')
    args = parser.parse_args()
    
    print(f"\n{'='*60}")
    print("回测验证")
    print(f"{'='*60}")
    
    # 加载模型
    if not Path(args.model).exists():
        print(f"[ERROR] 模型不存在: {args.model}")
        print("请先运行: python train_simple.py")
        return
    
    trees = load_model(args.model)
    print(f"[OK] 模型加载: {len(trees)} 棵树")
    
    # 加载数据
    fetcher = DataFetcher()
    df = fetcher.load_data('sector_data.csv')
    
    if df.empty:
        print("[ERROR] 没有数据")
        return
    
    # 过滤回测区间
    df['date'] = pd.to_datetime(df['date'])
    start_dt = pd.to_datetime(args.start)
    end_dt = pd.to_datetime(args.end)
    df = df[(df['date'] >= start_dt) & (df['date'] <= end_dt)]
    
    print(f"[OK] 回测区间: {args.start} 至 {args.end}")
    print(f"     数据量: {len(df)} 条")
    
    # 计算特征
    pipeline = FeaturePipeline()
    features_df = pipeline.process_all_sectors(df, save=False)
    
    # 运行回测
    print("\n[回测中...]")
    nav_df = backtest(df, features_df, trees)
    
    # 计算指标
    initial = nav_df['value'].iloc[0]
    final = nav_df['value'].iloc[-1]
    total_return = (final - initial) / initial * 100
    
    nav_df['returns'] = nav_df['value'].pct_change()
    sharpe = nav_df['returns'].mean() / nav_df['returns'].std() * np.sqrt(252)
    
    cummax = nav_df['value'].cummax()
    max_dd = ((nav_df['value'] - cummax) / cummax).min() * 100
    
    # 输出结果
    print(f"\n{'='*60}")
    print("回测结果")
    print(f"{'='*60}")
    print(f"初始资金: 1,000,000")
    print(f"最终资金: {final:,.0f}")
    print(f"总收益率: {total_return:+.2f}%")
    print(f"夏普比率: {sharpe:.3f}")
    print(f"最大回撤: {max_dd:.2f}%")
    print(f"{'='*60}")
    
    # 保存结果
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    nav_df.to_csv(RESULTS_DIR / 'backtest_result.csv', index=False, encoding='utf-8-sig')
    print(f"\n[OK] 结果已保存: {RESULTS_DIR / 'backtest_result.csv'}")


if __name__ == '__main__':
    main()
