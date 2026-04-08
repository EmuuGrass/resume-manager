#!/usr/bin/env python3
"""
多数据源板块数据获取 - 优化版 (东方财富 -> 同花顺)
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

# 板块列表 - 优化映射
SECTORS = {
    # 科技
    '半导体': {'em': '半导体', 'ths': '半导体'},
    '国产芯片': {'em': '国产芯片', 'ths': '国家大基金持股'},
    '人工智能': {'em': '人工智能', 'ths': '人工智能'},
    '国产软件': {'em': '国产软件', 'ths': '国产软件'},
    '5G概念': {'em': '5G概念', 'ths': '5G概念'},
    
    # 消费
    '白酒': {'em': '白酒', 'ths': '白酒概念'},
    '食品饮料': {'em': '食品饮料', 'ths': '食品加工制造'},
    '家用电器': {'em': '家用电器', 'ths': '家用电器'},
    '医药制造': {'em': '医药制造', 'ths': '生物制品'},
    '医疗器械': {'em': '医疗器械', 'ths': '医疗器械概念'},
    
    # 周期
    '煤炭行业': {'em': '煤炭行业', 'ths': '煤炭开采加工'},
    '钢铁行业': {'em': '钢铁行业', 'ths': '钢铁'},
    '有色金属': {'em': '有色金属', 'ths': '有色冶炼加工'},
    '化工行业': {'em': '化工行业', 'ths': '化学制品'},
    '水泥建材': {'em': '水泥建材', 'ths': '建筑材料'},
    
    # 金融
    '银行': {'em': '银行', 'ths': '银行'},
    '保险': {'em': '保险', 'ths': '保险及其他'},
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
    '电子元件': {'em': '电子元件', 'ths': '电子制造'},
}


def fetch_from_ths_direct(sector_key, sector_info, start_date, end_date, max_retries=2):
    """直接从同花顺获取数据 - 跳过东方财富"""
    sector_name = sector_info.get('ths', sector_info['em'])
    
    for attempt in range(max_retries):
        try:
            logger.info(f"[{sector_key}] 同花顺获取 {sector_name}...")
            
            df = ak.stock_board_industry_index_ths(
                symbol=sector_name,
                start_date=start_date,
                end_date=end_date
            )
            
            if df is None or df.empty:
                return None, "无数据"
            
            # 列名处理
            col_mapping = {
                '日期': 'date',
                '开盘价': 'open',
                '收盘价': 'close',
                '最高价': 'high',
                '最低价': 'low',
                '成交量': 'volume',
                '成交额': 'amount'
            }
            
            for old_col, new_col in col_mapping.items():
                if old_col in df.columns:
                    df[new_col] = df[old_col]
            
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date').reset_index(drop=True)
            df['sector'] = sector_key
            
            # 转换数值
            numeric_cols = ['open', 'close', 'high', 'low', 'volume', 'amount']
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # 计算涨跌幅
            df['pct_change'] = df['close'].pct_change() * 100
            
            logger.info(f"[{sector_key}] 成功: {len(df)} 条记录")
            return df, None
            
        except Exception as e:
            logger.warning(f"[{sector_key}] 同花顺尝试 {attempt+1}/{max_retries} 失败: {e}")
            if attempt < max_retries - 1:
                time.sleep(2)
            else:
                return None, str(e)
    
    return None, "达到最大重试次数"


def fetch_all_sectors_fast(start_date=None, end_date=None):
    """快速获取所有板块数据"""
    if start_date is None:
        start_date = (datetime.now() - timedelta(days=2)).strftime('%Y%m%d')
    if end_date is None:
        end_date = datetime.now().strftime('%Y%m%d')
    
    logger.info(f"开始下载数据: {start_date} 至 {end_date}")
    logger.info(f"共 {len(SECTORS)} 个板块")
    logger.info(f"数据源: 同花顺直接获取")
    
    all_data = []
    success_count = 0
    fail_count = 0
    failed_sectors = []
    
    sectors_items = list(SECTORS.items())
    for i, (sector_key, sector_info) in enumerate(sectors_items, 1):
        logger.info(f"\n[{i}/{len(sectors_items)}] {sector_key}")
        
        df, error = fetch_from_ths_direct(sector_key, sector_info, start_date, end_date)
        
        if df is not None and not df.empty:
            all_data.append(df)
            success_count += 1
        else:
            fail_count += 1
            failed_sectors.append(sector_key)
            logger.error(f"[{sector_key}] 获取失败: {error}")
        
        # 减少延迟以加快速度
        if i < len(sectors_items):
            time.sleep(0.5)
    
    logger.info(f"\n{'='*60}")
    logger.info(f"下载完成: 成功 {success_count}/{len(SECTORS)}, 失败 {fail_count}")
    if failed_sectors:
        logger.info(f"失败的板块: {failed_sectors}")
    logger.info(f"{'='*60}")
    
    if all_data:
        combined = pd.concat(all_data, ignore_index=True)
        return combined, success_count, fail_count, failed_sectors
    else:
        logger.error("没有成功获取任何数据")
        return pd.DataFrame(), 0, len(SECTORS), list(SECTORS.keys())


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
    
    print(f"\n总记录数: {len(df)}")
    print(f"板块数: {df['sector'].nunique()}")
    print(f"日期范围: {df['date'].min()} 至 {df['date'].max()}")
    
    return stats


def main():
    print(f"\n{'='*60}")
    print("股票板块数据下载 (优化版)")
    print(f"{'='*60}")
    print(f"数据源: 同花顺")
    print(f"数据类型: 板块历史K线")
    print(f"{'='*60}\n")
    
    end_date = datetime.now().strftime('%Y%m%d')
    start_date = (datetime.now() - timedelta(days=2)).strftime('%Y%m%d')
    
    df, success, fail, failed = fetch_all_sectors_fast(start_date=start_date, end_date=end_date)
    
    if not df.empty:
        save_data(df)
        
        print(f"\n[OK] 数据下载成功!")
        print(f"成功: {success} 个板块")
        if fail > 0:
            print(f"失败: {fail} 个板块 - {failed}")
        print(f"数据保存在: {DATA_DIR}")
        
        # 如果有失败，使用备用数据补充
        if fail > 0:
            print(f"\n注意: {fail} 个板块获取失败，新闻预测任务仍可使用其他板块的数据")
        
        return True
    else:
        print(f"\n[ERROR] 数据下载失败")
        print(f"\n建议:")
        print(f"  1. 检查网络连接")
        print(f"  2. 更新AKShare: pip install --upgrade akshare")
        print(f"  3. 使用备用数据: sector_data_fallback.csv 已可用")
        return False


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
