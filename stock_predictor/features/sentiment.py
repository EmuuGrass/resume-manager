#!/usr/bin/env python3
"""
情绪因子采集 - 整合华尔街见闻新闻数据
"""
import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import json
import re
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "sentiment"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 板块关键词映射
SECTOR_KEYWORDS = {
    '半导体': ['半导体', '芯片', '集成电路', '晶圆', '光刻机', '中芯国际', '台积电'],
    '芯片': ['芯片', '半导体', 'IC设计', '晶圆', '光刻', '麒麟芯片'],
    '人工智能': ['人工智能', 'AI', '大模型', 'ChatGPT', '算力', '深度学习', '机器学习'],
    '国产软件': ['软件', '操作系统', '数据库', '金山办公', '用友', '信创'],
    '5G通信': ['5G', '通信', '基站', '华为', '中兴通讯', '运营商'],
    '白酒': ['白酒', '茅台', '五粮液', '泸州老窖', '汾酒', '洋河'],
    '食品饮料': ['食品', '饮料', '乳业', '伊利', '蒙牛', '调味品'],
    '家电': ['家电', '美的', '格力', '海尔', '消费电子'],
    '医药': ['医药', '制药', '创新药', '恒瑞', '药明康德', 'CRO'],
    '医疗': ['医疗', '医疗器械', '迈瑞', '联影', '医疗设备'],
    '煤炭': ['煤炭', '煤矿', '神华', '兖矿', '能源', '保供'],
    '钢铁': ['钢铁', '宝钢', '鞍钢', '铁矿石', '螺纹钢'],
    '有色': ['有色', '铜', '铝', '锌', '镍', '新能源金属'],
    '化工': ['化工', '石化', '万华', '新材料', '化工品'],
    '建材': ['建材', '水泥', '海螺', '玻璃', '房地产链'],
    '银行': ['银行', '招商', '工行', '建行', '信贷', '息差'],
    '保险': ['保险', '平安', '人寿', '太保', '保费'],
    '券商': ['券商', '证券', '中信', '华泰', '投行', '成交量'],
    '地产': ['房地产', '地产', '万科', '保利', '房价', '销售'],
    '光伏': ['光伏', '太阳能', '隆基', '通威', '组件', '硅料'],
    '新能源车': ['新能源', '电动车', '比亚迪', '特斯拉', '锂电池', '宁德时代'],
    '电池': ['电池', '锂电', '宁德时代', '储能', '固态电池'],
    '储能': ['储能', '电池', '逆变器', '阳光电源', '储能系统'],
    '风电': ['风电', '风机', '金风', '明阳', '海上风电'],
    '汽车': ['汽车', '整车', '比亚迪', '长城', '吉利', '销量'],
    '机械': ['机械', '装备', '三一', '中联重科', '工程机械'],
    '军工': ['军工', '国防', '航发', '中航', '导弹', '卫星'],
    '电子': ['电子', '消费电子', '立讯', '歌尔', '苹果链'],
}

# 情绪词典
POSITIVE_WORDS = [
    '上涨', '大涨', '暴涨', '涨停', '拉升', '反弹', '突破', '创新高', '走强',
    '利好', '业绩大增', '超预期', '增持', '买入', '推荐', '看好', '增持',
    '强劲', '繁荣', '复苏', '增长', '扩张', '火热', '火爆', '强势',
    '机会', '潜力', '价值', '低估', '配置', '加仓', '龙头', '领跑',
    '政策利好', '补贴', '支持', '鼓励', '扶持', '红利', '改革'
]

NEGATIVE_WORDS = [
    '下跌', '大跌', '暴跌', '跌停', '跳水', '回调', '破位', '创新低', '走弱',
    '利空', '业绩下滑', '不及预期', '减持', '卖出', '回避', '看空', '减持',
    '疲软', '衰退', '萎缩', '下滑', '收缩', '冷淡', '低迷', '弱势',
    '风险', '泡沫', '高估', '减仓', '割肉', '崩盘', '危机',
    '监管', '整顿', '处罚', '罚款', '退市', '暴雷'
]

NEUTRAL_WORDS = [
    '震荡', '盘整', '横盘', '调整', '观望', '平稳', '持平',
    '符合预期', '中性', '维持', '关注', '跟踪', '等待'
]


def analyze_sentiment(text):
    """
    分析文本情绪
    
    Returns:
        dict: {'score': 0-1, 'sentiment': 'pos/neg/neu', 'confidence': 0-1}
    """
    if not text:
        return {'score': 0.5, 'sentiment': 'neu', 'confidence': 0}
    
    text = str(text)
    
    # 统计关键词
    pos_count = sum(1 for word in POSITIVE_WORDS if word in text)
    neg_count = sum(1 for word in NEGATIVE_WORDS if word in text)
    neu_count = sum(1 for word in NEUTRAL_WORDS if word in text)
    
    total = pos_count + neg_count + neu_count
    
    if total == 0:
        return {'score': 0.5, 'sentiment': 'neu', 'confidence': 0.1}
    
    # 计算情绪分数 (0-1)
    score = (pos_count - neg_count) / total * 0.5 + 0.5
    score = max(0, min(1, score))
    
    # 确定情绪类别
    if score > 0.6:
        sentiment = 'pos'
    elif score < 0.4:
        sentiment = 'neg'
    else:
        sentiment = 'neu'
    
    # 置信度
    confidence = min(1.0, total / 3)
    
    return {
        'score': score,
        'sentiment': sentiment,
        'confidence': confidence,
        'pos_count': pos_count,
        'neg_count': neg_count
    }


def fetch_wallstreetcn_news(limit=100):
    """
    获取华尔街见闻新闻
    
    Args:
        limit: 获取条数
    """
    API_URL = 'https://api.wallstreetcn.com/apiv1/content/articles'
    
    params = {
        'type': 'article',
        'order': '-created_at',
        'limit': limit
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'application/json',
        'Referer': 'https://wallstreetcn.com/'
    }
    
    try:
        response = requests.get(API_URL, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        # 检查API响应
        if not isinstance(data, dict):
            logger.error(f"API返回格式错误，期望字典，得到: {type(data)}")
            return []
        
        if data.get('code') != 20000:
            logger.error(f"API返回错误: code={data.get('code')}, message={data.get('message')}")
            return []
        
        articles = data.get('data', {}).get('items', [])
        logger.info(f"获取到 {len(articles)} 条新闻")
        
        return self._process_articles(articles)
        
    except Exception as e:
        logger.error(f"获取新闻失败: {e}")
        return []
        
        news_list = []
        for item in articles:
            # 安全地获取数据
            news_item = {
                'id': str(item.get('id', '')),
                'title': str(item.get('title', '')),
                'content': str(item.get('content_short', item.get('content', ''))),
                'time': str(item.get('created_at', '')),
                'author': '',
                'category': str(item.get('display_category', ''))
            }
            
            # 处理作者信息
            author = item.get('author')
            if isinstance(author, dict):
                news_item['author'] = str(author.get('display_name', author.get('name', '')))
            elif isinstance(author, str):
                news_item['author'] = author
            
            news_list.append(news_item)
            
            # 显示前几条新闻标题
            if len(news_list) <= 3:
                logger.debug(f"新闻 {len(news_list)}: {news_item['title'][:50]}...")
        
        return news_list
        
    except Exception as e:
        logger.error(f"获取新闻失败: {e}", exc_info=True)
        return []


def match_sector_news(news_item):
    """
    匹配新闻到相关板块
    
    Args:
        news_item: dict with 'title', 'content'
    
    Returns:
        list: 相关板块列表
    """
    text = f"{news_item.get('title', '')} {news_item.get('content', '')}"
    related_sectors = []
    
    for sector, keywords in SECTOR_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                related_sectors.append(sector)
                break
    
    return related_sectors


def calculate_sector_sentiment(news_list):
    """
    计算各板块的情绪指数
    
    Args:
        news_list: 新闻列表
    
    Returns:
        DataFrame with sector sentiment scores
    """
    sector_sentiments = {sector: [] for sector in SECTOR_KEYWORDS.keys()}
    
    for news in news_list:
        # 分析情绪
        text = f"{news.get('title', '')} {news.get('content', '')}"
        sentiment = analyze_sentiment(text)
        
        # 匹配板块
        related_sectors = match_sector_news(news)
        
        # 分配到相关板块
        for sector in related_sectors:
            sector_sentiments[sector].append({
                'time': news.get('time'),
                'score': sentiment['score'],
                'confidence': sentiment['confidence'],
                'title': news.get('title', '')[:50]
            })
    
    # 汇总各板块情绪
    results = []
    for sector, sentiments in sector_sentiments.items():
        if sentiments:
            # 加权平均 (按置信度加权)
            weights = [s['confidence'] for s in sentiments]
            scores = [s['score'] for s in sentiments]
            
            avg_score = np.average(scores, weights=weights) if sum(weights) > 0 else 0.5
            news_count = len(sentiments)
            
            results.append({
                'sector': sector,
                'sentiment_score': avg_score,
                'sentiment_label': '看多' if avg_score > 0.55 else '看空' if avg_score < 0.45 else '中性',
                'news_count': news_count,
                'confidence': np.mean(weights) if weights else 0
            })
        else:
            results.append({
                'sector': sector,
                'sentiment_score': 0.5,
                'sentiment_label': '中性',
                'news_count': 0,
                'confidence': 0
            })
    
    return pd.DataFrame(results)


def save_sentiment_data(df, filename='sector_sentiment.csv'):
    """保存情绪数据"""
    filepath = DATA_DIR / filename
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    logger.info(f"[OK] 情绪数据已保存: {filepath}")


def fetch_and_analyze():
    """获取并分析情绪"""
    print(f"\n{'='*60}")
    print("板块情绪分析")
    print(f"{'='*60}")
    
    # 获取新闻
    print("\n获取华尔街见闻新闻...")
    news_list = fetch_wallstreetcn_news(limit=100)
    
    if not news_list:
        print("[ERROR] 获取新闻失败")
        return None
    
    print(f"[OK] 获取 {len(news_list)} 条新闻")
    
    # 计算情绪
    print("\n分析各板块情绪...")
    sentiment_df = calculate_sector_sentiment(news_list)
    
    # 保存
    save_sentiment_data(sentiment_df)
    
    # 打印结果
    print(f"\n{'='*60}")
    print("情绪分析结果:")
    print(f"{'='*60}")
    
    # 看多板块
    bullish = sentiment_df[sentiment_df['sentiment_score'] > 0.55].sort_values('sentiment_score', ascending=False)
    print("\n看多板块:")
    for _, row in bullish.head(5).iterrows():
        print(f"  {row['sector']:12s} {row['sentiment_score']*100:.1f}% ({row['news_count']}条新闻)")
    
    # 看空板块
    bearish = sentiment_df[sentiment_df['sentiment_score'] < 0.45].sort_values('sentiment_score')
    print("\n看空板块:")
    for _, row in bearish.head(5).iterrows():
        print(f"  {row['sector']:12s} {row['sentiment_score']*100:.1f}% ({row['news_count']}条新闻)")
    
    print(f"\n{'='*60}")
    
    return sentiment_df


if __name__ == '__main__':
    fetch_and_analyze()
