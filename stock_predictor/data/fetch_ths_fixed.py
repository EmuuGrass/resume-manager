#!/usr/bin/env python3
"""
同花顺板块数据获取 - 修复版
使用同花顺支持的板块名称
"""
import akshare as ak
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import time
import logging
import sys

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 板块列表 - 仅使用同花顺支持的板块
SECTORS = {
    # 科技
    '半导体': '半导体',
    '国产芯片': '半导体',  # 映射到半导体
    '电子化学品': '电子化学品',
    '软件开发': '软件开发',
    '计算机设备': '计算机设备',
    '通信设备': '通信设备',
    
    # 消费
    '白酒': '白酒',
    '食品加工制造': '食品加工制造',
    '饮料制造': '饮料制造',
    '白色家电': '白色家电',
    '小家电': '小家电',
    '中药': '中药',
    '化学制药': '化学制药',
    '生物制品': '生物制品',
    '医疗器械': '医疗器械',
    '医疗服务': '医疗服务',
    '医药商业': '医药商业',
    
    # 周期
    '煤炭开采加工': '煤炭开采加工',
    '钢铁': '钢铁',
    '小金属': '小金属',
    '工业金属': '工业金属',
    '能源金属': '能源金属',
    '贵金属': '贵金属',
    '化学制品': '化学制品',
    '化学原料': '化学原料',
    '建筑材料': '建筑材料',
    '建筑装饰': '建筑装饰',
    '石油加工贸易': '石油加工贸易',
    '油气开采及服务': '油气开采及服务',
    
    # 金融
    '银行': '银行',
    '保险': '保险',
    '证券': '证券',
    '多元金融': '多元金融',
    '房地产': '房地产',
    
    # 新能源
    '光伏设备': '光伏设备',
    '电池': '电池',
    '电网设备': '电网设备',
    '风电设备': '风电设备',
    '电力': '电力',
    '其他电源设备': '其他电源设备',
    
    # 制造
    '汽车整车': '汽车整车',
    '汽车零部件': '汽车零部件',
    '专用设备': '专用设备',
    '通用设备': '通用设备',
    '自动化设备': '自动化设备',
    '军工装备': '军工装备',
    '消费电子': '消费电子',
    '元件': '元件',
    '光学光电子': '光学光电子',
    '电机': '电机',
}


def fetch_from_ths(sector_key, sector_name, start_date, end_date, max_retries=3):
    """从同花顺获取数据"""
    
    for attempt in range(max_retries):
        try:
            logger.info(f"[同花顺] 获取 {sector_key} (名称: {sector_name})...")
            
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
            
            # 计算涨跌幅
            if 'pct_change' not in df.columns:
                df['pct_change'] = df['close'].pct_change() * 100
            
            logger.info(f"[同花顺] {sector_key}: {len(df)} 条记录")
            return df, None
            
        except Exception as e:
            error_msg = str(e)
            logger.warning(f"[同花顺] {sector_key} 尝试 {attempt+1}/{max_retries} 失败: {error_msg[:100]}")
            if attempt < max_retries - 1:
                time.sleep(2 * (attempt + 1))
            else:
                return None, error_msg
    
    return None, "达到最大重试次数"


def fetch_all_sectors(start_date=None, end_date=None, delay=1.0):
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
    
    sectors_items = list(SECTORS.items())
    for i, (sector_key, sector_name) in enumerate(sectors_items, 1):
        logger.info(f"\n[{i}/{len(sectors_items)}] {sector_key}")
        
        df, error = fetch_from_ths(sector_key, sector_name, start_date, end_date)
        
        if df is not None and not df.empty:
            all_data.append(df)
            success_count += 1
        else:
            fail_count += 1
            failed_sectors.append((sector_key, error))
        
        if i < len(sectors_items):
            time.sleep(delay)
    
    logger.info(f"\n{'='*60}")
    logger.info(f"下载完成: 成功 {success_count}/{len(SECTORS)}, 失败 {fail_count}")
    if failed_sectors:
        logger.info(f"失败的板块: {[s[0] for s in failed_sectors]}")
    logger.info(f"{'='*60}")
    
    if all_data:
        combined = pd.concat(all_data, ignore_index=True)
        return combined, failed_sectors
    else:
        logger.error("没有成功获取任何数据")
        return pd.DataFrame(), failed_sectors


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
    
    return stats


def main():
    print(f"\n{'='*60}")
    print("股票板块数据下载 (同花顺修复版)")
    print(f"{'='*60}")
    print(f"数据源: 同花顺")
    print(f"数据类型: 板块历史K线")
    print(f"日期范围: 最近30天")
    print(f"板块数量: {len(SECTORS)}")
    print(f"{'='*60}\n")
    
    # 使用30天日期范围
    end_date = datetime.now().strftime('%Y%m%d')
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y%m%d')
    
    df, failed = fetch_all_sectors(start_date=start_date, end_date=end_date)
    
    if not df.empty:
        stats = save_data(df)
        
        print(f"\n{'='*60}")
        print("数据概览:")
        print(f"{'='*60}")
        print(f"总记录数: {len(df)}")
        print(f"板块数: {df['sector'].nunique()}")
        print(f"日期范围: {df['date'].min()} 至 {df['date'].max()}")
        print(f"\n各板块数据量:")
        print(stats.to_string(index=False))
        
        if failed:
            print(f"\n失败的板块 ({len(failed)}个):")
            for name, error in failed:
                print(f"  - {name}: {error[:60]}")
        
        print(f"\n[OK] 数据下载成功!")
        print(f"数据保存在: {DATA_DIR}")
        return 0
    else:
        print(f"\n[ERROR] 数据下载失败")
        print(f"\n建议:")
        print(f"  1. 检查网络连接")
        print(f"  2. 更新AKShare: pip install --upgrade akshare")
        print(f"  3. 稍后再试")
        return 1


if __name__ == '__main__':
    sys.exit(main())
