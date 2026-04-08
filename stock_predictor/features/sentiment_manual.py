#!/usr/bin/env python3
"""
手动设置情绪数据 - 当API不可用时使用
"""
import pandas as pd
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "sentiment"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 板块情绪配置 - 基于当前市场热点
# 分数: 0=极度看空, 0.5=中性, 1=极度看多
MANUAL_SENTIMENT = {
    # 科技 - AI热潮
    '半导体': 0.75,
    '芯片': 0.75,
    '人工智能': 0.85,  # AI热点
    '国产软件': 0.60,
    '5G通信': 0.55,
    
    # 消费 - 复苏缓慢
    '白酒': 0.45,
    '食品': 0.50,
    '家电': 0.55,
    '医药': 0.60,
    '医疗': 0.65,
    
    # 周期 - 供给侧改革
    '煤炭': 0.55,
    '钢铁': 0.50,
    '有色': 0.60,
    '化工': 0.55,
    '建材': 0.45,
    
    # 金融 - 息差压力
    '银行': 0.40,
    '保险': 0.45,
    '券商': 0.55,
    '地产': 0.35,
    
    # 新能源 - 产能过剩
    '光伏': 0.40,
    '新能源车': 0.50,
    '电池': 0.45,
    '储能': 0.55,
    '风电': 0.50,
    
    # 制造
    '汽车': 0.50,
    '机械': 0.55,
    '军工': 0.60,
    '电子': 0.65,
}


def create_manual_sentiment():
    """创建手动情绪数据"""
    today = datetime.now().strftime('%Y-%m-%d')
    
    data = []
    for sector, score in MANUAL_SENTIMENT.items():
        label = '看多' if score > 0.55 else '看空' if score < 0.45 else '中性'
        data.append({
            'sector': sector,
            'date': today,
            'sentiment_score': score,
            'sentiment_label': label,
            'news_count': 10,
            'confidence': 0.7,
            'source': 'manual'
        })
    
    df = pd.DataFrame(data)
    
    # 保存
    filepath = DATA_DIR / 'sector_sentiment_manual.csv'
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    
    print(f"[OK] 手动情绪数据已保存: {filepath}")
    print(f"\n情绪数据预览:")
    print(df[['sector', 'sentiment_score', 'sentiment_label']].to_string(index=False))
    
    return df


if __name__ == '__main__':
    print("="*60)
    print("手动设置板块情绪")
    print("="*60)
    print("\n基于当前市场热点手动配置情绪分数")
    print("你可以修改脚本中的 MANUAL_SENTIMENT 字典来调整\n")
    
    df = create_manual_sentiment()
    
    print(f"\n{'='*60}")
    print("看多板块 (Top 5):")
    bullish = df[df['sentiment_score'] > 0.55].sort_values('sentiment_score', ascending=False)
    for _, row in bullish.head(5).iterrows():
        print(f"  {row['sector']}: {row['sentiment_score']*100:.0f}%")
    
    print("\n看空板块 (Top 5):")
    bearish = df[df['sentiment_score'] < 0.45].sort_values('sentiment_score')
    for _, row in bearish.head(5).iterrows():
        print(f"  {row['sector']}: {row['sentiment_score']*100:.0f}%")
    
    print(f"\n{'='*60}")
    print("使用方法:")
    print("  python train_enhanced.py --sentiment --skip-sentiment-fetch")
    print(f"{'='*60}")
