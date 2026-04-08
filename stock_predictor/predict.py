#!/usr/bin/env python3
"""
预测脚本 - 极简版
"""
import argparse
import sys
from pathlib import Path
import pandas as pd
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))

from data.fetcher import DataFetcher, MODELS_DIR, FEATURES_DIR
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
    else:
        return predict_with_tree(x, tree['right'])


def predict(X, trees):
    """预测概率"""
    results = []
    for x in X:
        votes = [predict_with_tree(x, tree) for tree in trees]
        prob = np.mean(votes)
        results.append(prob)
    return np.array(results)


def main():
    parser = argparse.ArgumentParser(description='生成板块预测')
    parser.add_argument('--model', type=str, default=f'{MODELS_DIR}/model.pkl')
    parser.add_argument('--data', type=str, default='sector_data.csv', help='数据文件')
    parser.add_argument('--top', type=int, default=5, help='显示前N个板块')
    args = parser.parse_args()
    
    print(f"\n{'='*60}")
    print("股票板块预测")
    print(f"{'='*60}")
    
    # 加载模型
    if not Path(args.model).exists():
        print(f"[ERROR] 模型不存在: {args.model}")
        print("请先运行: python train_simple.py")
        return
    
    trees = load_model(args.model)
    print(f"[OK] 模型加载成功: {len(trees)} 棵树")
    
    # 加载数据
    fetcher = DataFetcher()
    df = fetcher.load_data('sector_data.csv')
    
    if df.empty:
        print("[ERROR] 没有数据")
        return
    
    # 计算特征
    pipeline = FeaturePipeline()
    features_df = pipeline.process_all_sectors(df, save=False)
    
    # 对每个板块进行预测
    results = []
    available_cols = [c for c in FEATURE_COLUMNS if c in features_df.columns]
    
    for sector in features_df['sector'].unique():
        sector_df = features_df[features_df['sector'] == sector]
        latest = sector_df.iloc[-1]
        
        X = sector_df[available_cols].iloc[-1:].values.astype(float)
        X = np.where(np.isfinite(X), X, 0)
        
        prob = predict(X, trees)[0]
        
        results.append({
            'sector': sector,
            'date': latest['date'],
            'close': latest['close'],
            'probability': prob,
            'signal': '看多' if prob > 0.55 else '看空' if prob < 0.45 else '中性'
        })
    
    # 排序并显示
    results_df = pd.DataFrame(results)
    bullish = results_df[results_df['probability'] > 0.5].sort_values('probability', ascending=False)
    bearish = results_df[results_df['probability'] <= 0.5].sort_values('probability')
    
    print(f"\n[预测日期] {results_df['date'].iloc[0]}")
    print(f"\n{'='*60}")
    print(f"看涨板块 (Top {args.top}):")
    print(f"{'='*60}")
    for _, row in bullish.head(args.top).iterrows():
        bar = '█' * int(row['probability'] * 20)
        print(f"{row['sector']:12s} {bar} {row['probability']*100:.1f}%")
    
    print(f"\n{'='*60}")
    print(f"看跌板块 (Top {args.top}):")
    print(f"{'='*60}")
    for _, row in bearish.head(args.top).iterrows():
        bar = '█' * int((1-row['probability']) * 20)
        print(f"{row['sector']:12s} {bar} {(1-row['probability'])*100:.1f}%")
    
    print(f"\n{'='*60}")
    print("[提示] 预测仅供参考，不构成投资建议")
    print(f"{'='*60}")


if __name__ == '__main__':
    main()
