#!/usr/bin/env python3
"""
明日预测 - 格式化输出
"""
import sys
from pathlib import Path
import pandas as pd
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))

from data.fetcher import DataFetcher, MODELS_DIR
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


def main():
    print("="*60)
    print("明日板块涨跌预测")
    print("="*60)
    print(f"预测日期: 2026年2月5日 (周三)")
    print("模型: 随机森林 (10棵树)")
    print("="*60)
    
    # 加载模型
    model_path = f'{MODELS_DIR}/model.pkl'
    if not Path(model_path).exists():
        print(f"[错误] 模型不存在: {model_path}")
        return
    
    trees = load_model(model_path)
    print(f"[OK] 模型已加载: {len(trees)} 棵树\n")
    
    # 加载数据
    fetcher = DataFetcher()
    df = fetcher.load_data('sector_data.csv')
    
    if df.empty:
        print("[错误] 没有数据")
        return
    
    # 计算特征
    print("计算技术指标...")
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
        
        # 确定信号强度
        if prob >= 0.7:
            strength = "强烈推荐"
            emoji = "[强推]"
        elif prob >= 0.6:
            strength = "推荐"
            emoji = "[推荐]"
        elif prob >= 0.55:
            strength = "偏多"
            emoji = "[偏多]"
        elif prob >= 0.45:
            strength = "中性"
            emoji = "[中性]"
        elif prob >= 0.4:
            strength = "偏空"
            emoji = "[偏空]"
        elif prob >= 0.3:
            strength = "回避"
            emoji = "[回避]"
        else:
            strength = "强烈回避"
            emoji = "[回避]"
        
        results.append({
            'sector': sector,
            'probability': prob,
            'signal': strength,
            'emoji': emoji,
            'close': latest['close'],
            'change_pct': latest['pct_change'] if not pd.isna(latest['pct_change']) else 0
        })
    
    # 排序
    results_df = pd.DataFrame(results)
    
    # 看涨板块
    print("\n" + "="*60)
    print("看涨板块 (按信心度排序)")
    print("="*60)
    bullish = results_df[results_df['probability'] > 0.5].sort_values('probability', ascending=False)
    for i, (_, row) in enumerate(bullish.iterrows(), 1):
        bar = "█" * int(row['probability'] * 20)
        spaces = "░" * (20 - int(row['probability'] * 20))
        print(f"{i:2d}. {row['emoji']} {row['sector']:12s} {bar}{spaces} {row['probability']*100:.1f}% ({row['signal']})")
    
    # 看跌板块
    print("\n" + "="*60)
    print("看跌板块 (按风险度排序)")
    print("="*60)
    bearish = results_df[results_df['probability'] <= 0.5].sort_values('probability')
    for i, (_, row) in enumerate(bearish.iterrows(), 1):
        bar = "█" * int((1-row['probability']) * 20)
        spaces = "░" * (20 - int((1-row['probability']) * 20))
        print(f"{i:2d}. {row['emoji']} {row['sector']:12s} {bar}{spaces} {(1-row['probability'])*100:.1f}% ({row['signal']})")
    
    # 今日回顾
    print("\n" + "="*60)
    print("今日板块表现回顾")
    print("="*60)
    top_performers = results_df.nlargest(3, 'change_pct')
    worst_performers = results_df.nsmallest(3, 'change_pct')
    
    print("今日涨幅前三:")
    for _, row in top_performers.iterrows():
        print(f"  📈 {row['sector']:12s} +{row['change_pct']:.2f}%")
    
    print("\n今日跌幅前三:")
    for _, row in worst_performers.iterrows():
        print(f"  📉 {row['sector']:12s} {row['change_pct']:.2f}%")
    
    # 投资建议
    print("\n" + "="*60)
    print("投资建议")
    print("="*60)
    top_pick = bullish.iloc[0] if len(bullish) > 0 else None
    if top_pick is not None:
        print(f"重点关注: {top_pick['sector']} (信心度 {top_pick['probability']*100:.1f}%)")
    
    avoid = bearish.iloc[0] if len(bearish) > 0 else None
    if avoid is not None:
        print(f"建议回避: {avoid['sector']} (下跌概率 {(1-avoid['probability'])*100:.1f}%)")
    
    print("\n" + "="*60)
    print("免责声明: 以上预测仅供参考，不构成投资建议")
    print("股市有风险，投资需谨慎")
    print("="*60)


if __name__ == '__main__':
    main()
