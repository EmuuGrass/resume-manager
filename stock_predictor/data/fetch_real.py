#!/usr/bin/env python3
"""
真实数据采集 - 使用AKShare获取真实板块数据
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

# 板块列表 - 使用AKShare支持的板块名称
SECTORS = {
    # 科技
    '半导体': '半导体',
    '国产芯片': '国产芯片',
    '人工智能': '人工智能',
    '国产软件': '国产软件',
    '5G概念': '5G概念',
    
    # 消费
    '白酒': '白酒',
    '食品饮料': '食品饮料',
    '家用电器': '家用电器',
    '医药制造': '医药制造',
    '医疗器械': '医疗器械',
    
    # 周期
    '煤炭行业': '煤炭行业',
    '钢铁行业': '钢铁行业',
    '有色金属': '有色金属',
    '化工行业': '化工行业',
    '水泥建材': '水泥建材',
    
    # 金融
    '银行': '银行',
    '保险': '保险',
    '券商概念': '券商概念',
    '房地产开发': '房地产开发',
    
    # 新能源
    '光伏设备': '光伏设备',
    '锂电池': '锂电池',
    '储能': '储能',
    '风电设备': '风电设备',
    '新能源车': '新能源车',
    
    # 制造
    '汽车整车': '汽车整车',
    '专用设备': '专用设备',
    '航天航空': '航天航空',
    '电子元件': '电子元件',
}


def fetch_sector_data_em(sector_name, start_date, end_date, max_retries=3):
    """
    从东方财富获取板块历史数据
    
    Args:
        sector_name: 板块名称
        start_date: 开始日期 (YYYYMMDD)
        end_date: 结束日期 (YYYYMMDD)
    """
    for attempt in range(max_retries):
        try:
            # 格式化日期
            start = f"{start_date[:4]}-{start_date[4:6]}-{start_date[6:]}"
            end = f"{end_date[:4]}-{end_date[4:6]}-{end_date[6:]}"
            
            logger.info(f"获取 {sector_name} ({start} 至 {end})...")
            
            # 使用AKShare获取板块历史行情
            df = ak.stock_board_industry_hist_em(
                symbol=sector_name,
                period="日k",
                start_date=start,
                end_date=end,
                adjust=""
            )
            
            if df is None or df.empty:
                logger.warning(f"{sector_name} 无数据")
                return None
            
            # 标准化列名
            df.columns = [col.lower().replace(' ', '_') for col in df.columns]
            
            # 转换日期
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'])
            elif '日期' in df.columns:
                df['date'] = pd.to_datetime(df['日期'])
            
            df = df.sort_values('date').reset_index(drop=True)
            
            # 确保必要列存在
            required_cols = ['open', 'close', 'high', 'low', 'volume']
            col_mapping = {
                '开盘': 'open', '收盘': 'close', '最高': 'high', 
                '最低': 'low', '成交量': 'volume', '成交额': 'amount'
            }
            
            for old_col, new_col in col_mapping.items():
                if old_col in df.columns and new_col not in df.columns:
                    df[new_col] = df[old_col]
            
            # 添加板块信息
            df['sector'] = sector_name
            
            # 转换数值类型
            numeric_cols = ['open', 'close', 'high', 'low', 'volume', 'amount']
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # 计算涨跌幅
            df['pct_change'] = df['close'].pct_change() * 100
            
            logger.info(f"[OK] {sector_name}: {len(df)} 条记录")
            return df
            
        except Exception as e:
            logger.error(f"尝试 {attempt+1}/{max_retries} 失败: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
            else:
                logger.error(f"获取 {sector_name} 最终失败")
                return None


def fetch_all_sectors(start_date=None, end_date=None, delay=1):
    """
    获取所有板块数据
    """
    if start_date is None:
        start_date = (datetime.now() - timedelta(days=2)).strftime('%Y%m%d')
    if end_date is None:
        end_date = datetime.now().strftime('%Y%m%d')
    
    logger.info(f"开始下载真实数据: {start_date} 至 {end_date}")
    logger.info(f"共 {len(SECTORS)} 个板块")
    
    all_data = []
    success_count = 0
    fail_count = 0
    failed_sectors = []
    
    for i, (sector_key, sector_name) in enumerate(SECTORS.items(), 1):
        logger.info(f"\n[{i}/{len(SECTORS)}] {sector_name}")
        
        df = fetch_sector_data_em(sector_name, start_date, end_date)
        
        if df is not None and not df.empty:
            all_data.append(df)
            success_count += 1
        else:
            fail_count += 1
            failed_sectors.append(sector_name)
        
        if i < len(SECTORS):
            time.sleep(delay)
    
    logger.info(f"\n{'='*60}")
    logger.info(f"下载完成: 成功 {success_count}/{len(SECTORS)}, 失败 {fail_count}")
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
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    logger.info(f"[OK] 数据已保存: {filepath}")
    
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
    print("股票板块真实数据下载 (AKShare)")
    print(f"{'='*60}")
    print(f"数据源: 东方财富")
    print(f"数据类型: 板块历史K线")
    print(f"{'='*60}\n")
    
    # 下载近2天数据
    end_date = datetime.now().strftime('%Y%m%d')
    start_date = (datetime.now() - timedelta(days=2)).strftime('%Y%m%d')
    
    df = fetch_all_sectors(start_date=start_date, end_date=end_date)
    
    if not df.empty:
        save_data(df)
        
        print(f"\n[OK] 数据下载成功!")
        print(f"数据保存在: {DATA_DIR}")
        print(f"\n使用真实数据训练:")
        print(f"  python train_simple.py --data sector_data_real.csv")
    else:
        print(f"\n[ERROR] 数据下载失败")
        print(f"\n可能的原因:")
        print(f"  1. 网络连接问题")
        print(f"  2. AKShare接口暂时不可用")
        print(f"  3. 板块名称已更改")
        print(f"\n建议:")
        print(f"  1. 检查网络连接")
        print(f"  2. 更新AKShare: pip install --upgrade akshare")
        print(f"  3. 使用模拟数据: python data/fetcher.py")


if __name__ == '__main__':
    main()
