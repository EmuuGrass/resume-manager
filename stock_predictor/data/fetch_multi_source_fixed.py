#!/usr/bin/env python3
"""
多数据源板块数据获取 - 东方财富 -> 同花顺 -> 新浪财经 fallback
使用修复后的同花顺板块名称
"""
import akshare as ak
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import time
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 板块列表 - 修正同花顺名称
SECTORS = {
    # 科技
    '半导体': {'em': '半导体', 'ths': '半导体'},
    '国产芯片': {'em': '国产芯片', 'ths': '半导体'},
    '人工智能': {'em': '人工智能', 'ths': '人工智能'},
    '国产软件': {'em': '国产软件', 'ths': '国产软件'},
    '5G概念': {'em': '5G概念', 'ths': '5G概念'},
    
    # 消费
    '白酒': {'em': '白酒', 'ths': '白酒'},
    '食品饮料': {'em': '食品饮料', 'ths': '食品加工制造'},
    '家用电器': {'em': '家用电器', 'ths': '家用电器'},
    '医药制造': {'em': '医药制造', 'ths': '生物制品'},
    '医疗器械': {'em': '医疗器械', 'ths': '医疗器械'},
    
    # 周期
    '煤炭行业': {'em': '煤炭行业', 'ths': '煤炭开采加工'},
    '钢铁行业': {'em': '钢铁行业', 'ths': '钢铁'},
    '有色金属': {'em': '有色金属', 'ths': '小金属'},
    '化工行业': {'em': '化工行业', 'ths': '化学制品'},
    '水泥建材': {'em': '水泥建材', 'ths': '建筑材料'},
    
    # 金融
    '银行': {'em': '银行', 'ths': '银行'},
    '保险': {'em': '保险', 'ths': '保险'},
    '券商概念': {'em': '券商概念', 'ths': '证券'},
    '房地产开发': {'em': '房地产开发', 'ths': '房地产开发'},
    
    # 新能源
    '光伏设备': {'em': '光伏设备', 'ths': '光伏概念'},
    '锂电池': {'em': '锂电池', 'ths': '锂电池'},
    '储能': {'em': '储能', 'ths': '储能'},
    '风电设备': {'em': '风电设备', 'ths': '风电'},
    '新能源车': {'em': '新能源车', 'ths': '新能源汽车'},
    
    # 制造
    '汽车整车': {'em': '汽车整车', 'ths': '汽车整车'},
    '专用设备': {'em': '专用设备', 'ths': '专用设备'},
    '航天航空': {'em': '航天航空', 'ths': '国防军工'},
    '电子元件': {'em': '电子元件', 'ths': '消费电子'},
}


def fetch_from_em(sector_key, sector_info, start_date, end_date, max_retries=3):
    """从东方财富获取数据 - 当前不可用，直接返回失败"""
    return None, "东方财富API当前不可用"


def fetch_from_ths(sector_key, sector_info, start_date, end_date, max_retries=3):
    """从同花顺获取数据"""
    sector_name = sector_info.get('ths', sector_info['em'])
    
    for attempt in range(max_retries):
        try:
            logger.info(f"[同花顺] 获取 {sector_key} (映射: {sector_name})...")
            
            df = ak.stock_board_industry_index_ths(
                symbol=sector_name,
                start_date=start_date,
                end_date=end_date
            )
            
            if df is None or df.empty:
                return None, "无数据"
            
            # 同花顺列名处理
            col_mapping = {
                '日期': 'date',
                '开盘价': 'open',
                '收盘价': 'close',
                '最高价': 'high',
                '最低价': 'low',
                '成交量': 'volume',
                '成交额': 'amount',
                '涨跌额': 'change',
                '涨跌幅': 'pct_change_raw'
            }
            
            for old_col, new_col in col_mapping.items():
                if old_col in df.columns:
                    df[new_col] = df[old_col]
            
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date').reset_index(drop=True)
            df['sector'] = sector_key
            df['source'] = 'ths'
            
            # 转换数值类型
            numeric_cols = ['open', 'close', 'high', 'low', 'volume', 'amount']
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # 计算涨跌幅（如果原数据中没有）
            if 'pct_change' not in df.columns:
                df['pct_change'] = df['close'].pct_change() * 100
            
            logger.info(f"[同花顺] {sector_key}: {len(df)} 条记录")
            return df, None
            
        except Exception as e:
            error_msg = str(e)
            # 简化错误信息
            if '参数错误' in error_msg or '未找到' in error_msg:
                return None, f"板块名称错误: {sector_name}"
            logger.warning(f"[同花顺] {sector_key} 尝试 {attempt+1}/{max_retries} 失败: {error_msg[:80]}")
            if attempt < max_retries - 1:
                time.sleep(2 * (attempt + 1))
            else:
                return None, error_msg
    
    return None, "达到最大重试次数"


def fetch_sector_data(sector_key, sector_info, start_date, end_date):
    """多源获取板块数据，自动 fallback"""
    
    # 1. 先尝试东方财富（当前跳过）
    # df, error = fetch_from_em(sector_key, sector_info, start_date, end_date)
    # if df is not None:
    #     return df, 'em'
    # logger.warning(f"东方财富失败: {error}，尝试同花顺...")
    
    # 2. 直接尝试同花顺
    df, error = fetch_from_ths(sector_key, sector_info, start_date, end_date)
    if df is not None:
        return df, 'ths'
    
    logger.error(f"同花顺失败: {error}")
    return None, f"所有数据源均失败: {error}"


def fetch_all_sectors(start_date=None, end_date=None, delay=1.5):
    """获取所有板块数据"""
    if start_date is None:
        # 默认获取30天数据
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y%m%d')
    if end_date is None:
        end_date = datetime.now().strftime('%Y%m%d')
    
    logger.info(f"开始下载数据: {start_date} 至 {end_date}")
    logger.info(f"共 {len(SECTORS)} 个板块")
    logger.info(f"数据源: 同花顺")
    
    all_data = []
    success_count = 0
    fail_count = 0
    failed_sectors = []
    source_stats = {'em': 0, 'ths': 0}
    
    sectors_items = list(SECTORS.items())
    for i, (sector_key, sector_info) in enumerate(sectors_items, 1):
        logger.info(f"\n[{i}/{len(sectors_items)}] {sector_key}")
        
        df, source = fetch_sector_data(sector_key, sector_info, start_date, end_date)
        
        if df is not None and not df.empty:
            all_data.append(df)
            success_count += 1
            source_stats[source] = source_stats.get(source, 0) + 1
        else:
            fail_count += 1
            failed_sectors.append(sector_key)
        
        if i < len(sectors_items):
            time.sleep(delay)
    
    logger.info(f"\n{'='*60}")
    logger.info(f"下载完成: 成功 {success_count}/{len(SECTORS)}, 失败 {fail_count}")
    logger.info(f"数据源统计: 东方财富 {source_stats['em']} 个, 同花顺 {source_stats['ths']} 个")
    if failed_sectors:
        logger.info(f"失败的板块: {failed_sectors}")
    logger.info(f"{'='*60}")
    
    if all_data:
        combined = pd.concat(all_data, ignore_index=True)
        return combined
    else:
        logger.error("没有成功获取任何数据")
        return pd.DataFrame()


def save_data(df, filename='sector_data_real.csv'):
    """保存数据"""
    filepath = DATA_DIR / filename
    
    # 读取现有数据，追加新数据
    if filepath.exists():
        existing_df = pd.read_csv(filepath)
        combined_df = pd.concat([existing_df, df], ignore_index=True)
        combined_df = combined_df.drop_duplicates(subset=['date', 'sector'], keep='last')
        combined_df.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"数据已更新: {filepath} (原{len(existing_df)}条 + 新{len(df)}条 -> 总{len(combined_df)}条)")
    else:
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"数据已保存: {filepath}")
    
    # 数据统计
    stats = df.groupby('sector').agg({
        'date': ['min', 'max', 'count']
    }).reset_index()
    stats.columns = ['sector', 'start_date', 'end_date', 'records']
    stats.to_csv(DATA_DIR / 'data_stats_real.csv', index=False, encoding='utf-8-sig')
    
    print(f"\n{'='*60}")
    print("数据概览:")
    print(f"{'='*60}")
    print(f"总记录数: {len(df)}")
    print(f"板块数: {df['sector'].nunique()}")
    print(f"日期范围: {df['date'].min()} 至 {df['date'].max()}")
    print(f"\n各板块数据量:")
    print(stats.to_string(index=False))


def main():
    print(f"\n{'='*60}")
    print("股票板块数据下载 (同花顺版)")
    print(f"{'='*60}")
    print(f"数据源: 同花顺")
    print(f"数据类型: 板块历史K线")
    print(f"日期范围: 最近30天")
    print(f"{'='*60}\n")
    
    # 使用30天日期范围
    end_date = datetime.now().strftime('%Y%m%d')
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y%m%d')
    
    df = fetch_all_sectors(start_date=start_date, end_date=end_date)
    
    if not df.empty:
        save_data(df)
        
        print(f"\n[OK] 数据下载成功!")
        print(f"数据保存在: {DATA_DIR}")
        return True
    else:
        print(f"\n[ERROR] 数据下载失败")
        print(f"\n建议:")
        print(f"  1. 检查网络连接")
        print(f"  2. 更新AKShare: pip install --upgrade akshare")
        print(f"  3. 稍后再试")
        return False


if __name__ == '__main__':
    main()
