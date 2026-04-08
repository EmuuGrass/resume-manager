#!/usr/bin/env python3
"""
真实数据采集 - 使用雅虎财经获取A股ETF数据作为板块代理
"""
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import logging
import time

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# A股ETF列表 - 作为板块代理
# ETF代码格式: 代码.SS (上交所) 或 代码.SZ (深交所)
SECTOR_ETFS = {
    # 科技
    '半导体': '512480.SS',      # 半导体ETF
    '芯片': '159995.SZ',        # 芯片ETF
    '人工智能': '159819.SZ',    # 人工智能ETF
    '软件': '515230.SS',        # 软件ETF
    '5G通信': '515050.SS',      # 5G通信ETF
    
    # 消费
    '白酒': '512690.SS',        # 酒ETF
    '食品': '159843.SZ',        # 食品饮料ETF
    '家电': '159996.SZ',        # 家电ETF
    '医药': '512010.SS',        # 医药ETF
    '医疗': '512170.SS',        # 医疗ETF
    
    # 周期
    '煤炭': '515220.SS',        # 煤炭ETF
    '钢铁': '515210.SS',        # 钢铁ETF
    '有色': '512400.SS',        # 有色ETF
    '化工': '159870.SZ',        # 化工ETF
    '建材': '159745.SZ',        # 建材ETF
    
    # 金融
    '银行': '512800.SS',        # 银行ETF
    '保险': '515330.SS',        # 保险证券ETF
    '券商': '512000.SS',        # 券商ETF
    '地产': '512200.SS',        # 地产ETF
    
    # 新能源
    '光伏': '159857.SZ',        # 光伏ETF
    '新能源车': '515030.SS',    # 新能源车ETF
    '电池': '159755.SZ',        # 电池ETF
    '储能': '159866.SZ',        # 储能ETF
    '碳中和': '159790.SZ',      # 碳中和ETF
    
    # 制造
    '汽车': '516110.SS',        # 汽车ETF
    '机械': '159886.SZ',        # 机械ETF
    '军工': '512810.SS',        # 军工ETF
    '电子': '159997.SZ',        # 电子ETF
}


def fetch_etf_data(symbol, sector_name, start_date, end_date, max_retries=3):
    """
    获取ETF历史数据
    
    Args:
        symbol: ETF代码 (如 '512480.SS')
        sector_name: 板块名称
        start_date: 开始日期
        end_date: 结束日期
    """
    import time
    
    for attempt in range(max_retries):
        try:
            logger.info(f"获取 {sector_name} ({symbol})...")
            
            # 使用yfinance获取数据
            ticker = yf.Ticker(symbol)
            df = ticker.history(start=start_date, end=end_date)
            
            if df is None or df.empty:
                logger.warning(f"{sector_name} 无数据")
                return None
            
            # 标准化列名
            df = df.reset_index()
            df.columns = [col.lower().replace(' ', '_') for col in df.columns]
            
            # 重命名列
            col_mapping = {
                'date': 'date',
                'open': 'open',
                'high': 'high',
                'low': 'low',
                'close': 'close',
                'volume': 'volume',
            }
            
            df = df.rename(columns=col_mapping)
            
            # 转换日期
            df['date'] = pd.to_datetime(df['date']).dt.tz_localize(None)
            
            # 添加板块信息
            df['sector'] = sector_name
            
            # 计算成交额 (用均价*成交量估算)
            df['amount'] = df['close'] * df['volume']
            
            # 计算涨跌幅
            df['pct_change'] = df['close'].pct_change() * 100
            
            logger.info(f"[OK] {sector_name}: {len(df)} 条记录")
            return df[['date', 'sector', 'open', 'high', 'low', 'close', 'volume', 'amount', 'pct_change']]
            
        except Exception as e:
            logger.error(f"尝试 {attempt+1}/{max_retries} 失败: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
            else:
                logger.error(f"获取 {sector_name} 最终失败")
                return None


def fetch_all_etfs(start_date=None, end_date=None, delay=0.5):
    """
    获取所有ETF数据
    """
    if start_date is None:
        start_date = (datetime.now() - timedelta(days=730)).strftime('%Y-%m-%d')
    if end_date is None:
        end_date = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    
    logger.info(f"开始下载ETF数据: {start_date} 至 {end_date}")
    logger.info(f"共 {len(SECTOR_ETFS)} 个板块")
    
    all_data = []
    success_count = 0
    fail_count = 0
    failed_sectors = []
    
    for i, (sector_name, symbol) in enumerate(SECTOR_ETFS.items(), 1):
        logger.info(f"\n[{i}/{len(SECTOR_ETFS)}] {sector_name}")
        
        df = fetch_etf_data(symbol, sector_name, start_date, end_date)
        
        if df is not None and not df.empty:
            all_data.append(df)
            success_count += 1
        else:
            fail_count += 1
            failed_sectors.append(sector_name)
        
        if i < len(SECTOR_ETFS):
            time.sleep(delay)
    
    logger.info(f"\n{'='*60}")
    logger.info(f"下载完成: 成功 {success_count}/{len(SECTOR_ETFS)}, 失败 {fail_count}")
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
    print("A股板块真实数据下载 (雅虎财经)")
    print(f"{'='*60}")
    print(f"数据源: Yahoo Finance")
    print(f"数据类型: A股ETF (作为板块代理)")
    print(f"{'='*60}\n")
    
    # 下载近2年数据
    end_date = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=730)).strftime('%Y-%m-%d')
    
    df = fetch_all_etfs(start_date=start_date, end_date=end_date)
    
    if not df.empty:
        save_data(df)
        
        print(f"\n{'='*60}")
        print("[OK] 数据下载成功!")
        print(f"{'='*60}")
        print(f"\n使用真实数据训练:")
        print(f"  python train_simple.py --data sector_data_real.csv")
        print(f"\n生成预测:")
        print(f"  python predict.py")
    else:
        print(f"\n{'='*60}")
        print("[ERROR] 数据下载失败")
        print(f"{'='*60}")
        print(f"\n备用方案:")
        print(f"  1. 使用模拟数据: python data/fetcher.py")
        print(f"  2. 手动导入CSV: 见 data/import_template.py")


if __name__ == '__main__':
    main()
