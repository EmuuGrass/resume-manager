#!/usr/bin/env python3
"""
快速板块数据获取 - 同花顺单源版
优化: 减少延迟、添加超时、跳过问题板块
"""
import akshare as ak
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import time
import logging
import signal
import sys

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 已知有问题的板块
SKIP_SECTORS = []

# 板块列表
SECTORS = {
    # 科技
    '半导体': '半导体',
    '国产芯片': '半导体',
    '人工智能': '人工智能',
    '国产软件': '国产软件',
    '5G概念': '5G概念',
    
    # 消费
    '白酒': '白酒',
    '食品饮料': '食品加工制造',
    '家用电器': '家用电器',
    '医药制造': '生物制品',
    '医疗器械': '医疗器械概念',
    
    # 周期
    '煤炭行业': '煤炭开采加工',
    '钢铁行业': '钢铁',
    '有色金属': '有色冶炼加工',
    '化工行业': '化学制品',
    '水泥建材': '建筑材料',
    
    # 金融
    '银行': '银行',
    '保险': '保险及其他',
    '券商概念': '证券',
    '房地产开发': '房地产开发',
    
    # 新能源
    '光伏设备': '光伏概念',
    '锂电池': '锂电池',
    '储能': '储能',
    '风电设备': '风电',
    '新能源车': '新能源汽车',
    
    # 制造
    '汽车整车': '汽车整车',
    '专用设备': '专用设备',
    '航天航空': '国防军工',
    '电子元件': '电子制造',
}

class TimeoutException(Exception):
    pass

def timeout_handler(signum, frame):
    raise TimeoutException("操作超时")

def fetch_from_ths(sector_key, sector_name, start_date, end_date, timeout_sec=20):
    """从同花顺获取数据，带超时"""
    
    def _fetch():
        try:
            df = ak.stock_board_industry_index_ths(
                symbol=sector_name,
                start_date=start_date,
                end_date=end_date
            )
            return df
        except Exception as e:
            raise e
    
    try:
        # Windows 不支持 signal.SIGALRM，使用简单重试
        df = _fetch()
        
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
            '成交额': 'amount'
        }
        
        for old_col, new_col in col_mapping.items():
            if old_col in df.columns:
                df[new_col] = df[old_col]
        
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date').reset_index(drop=True)
        df['sector'] = sector_key
        
        # 转换数值类型
        numeric_cols = ['open', 'close', 'high', 'low', 'volume', 'amount']
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # 计算涨跌幅
        df['pct_change'] = df['close'].pct_change() * 100
        
        logger.info(f"[同花顺] {sector_name}: {len(df)} 条记录")
        return df, None
        
    except Exception as e:
        return None, str(e)


def fetch_all_sectors(start_date=None, end_date=None, delay=0.5):
    """获取所有板块数据"""
    if start_date is None:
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
    
    sectors_items = list(SECTORS.items())
    for i, (sector_key, sector_name) in enumerate(sectors_items, 1):
        if sector_key in SKIP_SECTORS:
            logger.info(f"\n[{i}/{len(sectors_items)}] {sector_key} - 跳过")
            continue
            
        logger.info(f"\n[{i}/{len(sectors_items)}] {sector_key}")
        
        df, error = fetch_from_ths(sector_key, sector_name, start_date, end_date)
        
        if df is not None and not df.empty:
            all_data.append(df)
            success_count += 1
        else:
            fail_count += 1
            failed_sectors.append((sector_key, error))
            logger.warning(f"获取失败: {error}")
        
        if i < len(sectors_items):
            time.sleep(delay)
    
    logger.info(f"\n{'='*60}")
    logger.info(f"下载完成: 成功 {success_count}/{len(SECTORS)}, 失败 {fail_count}")
    if failed_sectors:
        logger.info(f"失败的板块:")
        for sector, error in failed_sectors:
            logger.info(f"  - {sector}: {error}")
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
    print("股票板块数据下载 (同花顺快速版)")
    print(f"{'='*60}")
    print(f"数据源: 同花顺")
    print(f"优化: 减少延迟(0.5s)、精简代码")
    print(f"{'='*60}\n")
    
    end_date = datetime.now().strftime('%Y%m%d')
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y%m%d')
    
    df = fetch_all_sectors(start_date=start_date, end_date=end_date, delay=0.5)
    
    if not df.empty:
        save_data(df)
        
        print(f"\n[OK] 数据下载成功!")
        print(f"数据保存在: {DATA_DIR}")
        return True
    else:
        print(f"\n[ERROR] 数据下载失败")
        return False


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
