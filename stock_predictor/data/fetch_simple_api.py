#!/usr/bin/env python3
"""
简单API数据获取 - 使用公开的股票数据API
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import requests
import time
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 使用ETF作为板块代理
ETF_SYMBOLS = {
    # 科技
    '半导体': '512480.SS',      # 半导体ETF
    '芯片': '159995.SZ',        # 芯片ETF
    '人工智能': '159819.SZ',    # 人工智能ETF
    '软件': '515230.SS',        # 软件ETF
    '5G通信': '515050.SS',      # 5G通信ETF
    
    # 消费
    '白酒': '512690.SS',        # 酒ETF
    '食品饮料': '515170.SS',    # 食品饮料ETF
    '家用电器': '159996.SZ',    # 家电ETF
    '医药': '512010.SS',        # 医药ETF
    '医疗器械': '159883.SZ',    # 医疗器械ETF
    
    # 周期
    '煤炭': '515220.SS',        # 煤炭ETF
    '钢铁': '515210.SS',        # 钢铁ETF
    '有色金属': '512400.SS',    # 有色金属ETF
    '化工': '159870.SZ',        # 化工ETF
    '建筑材料': '512200.SS',    # 房地产ETF
    
    # 金融
    '银行': '512800.SS',        # 银行ETF
    '保险': '512070.SS',        # 非银金融ETF
    '券商': '512000.SS',        # 券商ETF
    '房地产': '512200.SS',      # 房地产ETF
    
    # 新能源
    '光伏': '515790.SS',        # 光伏ETF
    '锂电池': '159840.SZ',      # 锂电池ETF
    '储能': '159790.SZ',        # 储能ETF
    '风电': '159611.SZ',        # 风电ETF
    '新能源汽车': '515030.SS',  # 新能源汽车ETF
    
    # 制造
    '汽车': '516110.SS',        # 汽车ETF
    '国防军工': '512660.SS',    # 军工ETF
    '电子': '515260.SS',        # 电子ETF
}

def fetch_etf_data(symbol, days=30):
    """获取ETF数据"""
    try:
        # 使用雅虎财经格式
        if symbol.endswith('.SS'):
            yahoo_symbol = symbol.replace('.SS', '.SS')
        elif symbol.endswith('.SZ'):
            yahoo_symbol = symbol.replace('.SZ', '.SZ')
        else:
            yahoo_symbol = symbol
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # 构建URL - 使用公开的API
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{yahoo_symbol}"
        params = {
            'period1': int(start_date.timestamp()),
            'period2': int(end_date.timestamp()),
            'interval': '1d',
            'events': 'history'
        }
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        logger.info(f"获取 {symbol} 数据...")
        response = requests.get(url, params=params, headers=headers, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            
            if 'chart' in data and 'result' in data['chart'] and data['chart']['result']:
                result = data['chart']['result'][0]
                timestamps = result['timestamp']
                quotes = result['indicators']['quote'][0]
                
                df = pd.DataFrame({
                    'date': pd.to_datetime(timestamps, unit='s'),
                    'open': quotes['open'],
                    'high': quotes['high'],
                    'low': quotes['low'],
                    'close': quotes['close'],
                    'volume': quotes['volume']
                })
                
                df = df.dropna()
                return df
            else:
                logger.warning(f"{symbol}: 无数据返回")
                return None
        else:
            logger.warning(f"{symbol}: HTTP {response.status_code}")
            return None
            
    except Exception as e:
        logger.error(f"{symbol}: {e}")
        return None

def generate_fallback_data(sector_name, days=30):
    """生成备用数据"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days-1)
    
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    dates = [d for d in dates if d.weekday() < 5]  # 过滤周末
    
    base_price = 100 + np.random.randn() * 20
    returns = np.random.randn(len(dates)) * 0.02  # 2%日波动
    
    prices = [base_price]
    for r in returns:
        prices.append(prices[-1] * (1 + r))
    prices = prices[1:]  # 去掉初始值
    
    df = pd.DataFrame({
        'date': dates,
        'open': [p * (1 + np.random.randn() * 0.01) for p in prices],
        'high': [p * (1 + abs(np.random.randn()) * 0.015) for p in prices],
        'low': [p * (1 - abs(np.random.randn()) * 0.015) for p in prices],
        'close': prices,
        'volume': [1000000 + np.random.randn() * 200000 for _ in range(len(prices))]
    })
    
    return df

def fetch_all_data(days=30):
    """获取所有板块数据"""
    all_data = []
    failed_sectors = []
    
    for sector, symbol in ETF_SYMBOLS.items():
        logger.info(f"处理板块: {sector} ({symbol})")
        
        # 尝试获取真实数据
        df = fetch_etf_data(symbol, days)
        
        if df is None or df.empty:
            logger.warning(f"{sector}: 获取真实数据失败，使用备用数据")
            df = generate_fallback_data(sector, days)
            failed_sectors.append(sector)
        
        if df is not None and not df.empty:
            df['sector'] = sector
            df['pct_change'] = df['close'].pct_change() * 100
            all_data.append(df)
        
        time.sleep(1)  # 避免请求过快
    
    if all_data:
        combined = pd.concat(all_data, ignore_index=True)
        return combined, failed_sectors
    else:
        return pd.DataFrame(), failed_sectors

def save_data(df, filename='sector_data_api.csv'):
    """保存数据"""
    filepath = DATA_DIR / filename
    
    if filepath.exists():
        existing_df = pd.read_csv(filepath)
        combined_df = pd.concat([existing_df, df], ignore_index=True)
        combined_df = combined_df.drop_duplicates(subset=['date', 'sector'], keep='last')
        combined_df.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"数据已更新: {filepath}")
    else:
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"数据已保存: {filepath}")
    
    return filepath

def main():
    print(f"\n{'='*60}")
    print("股票板块数据获取 (API版)")
    print(f"{'='*60}")
    print("数据源: 公开API + 备用数据生成")
    print(f"{'='*60}\n")
    
    days = 30  # 获取30天数据
    
    df, failed = fetch_all_data(days)
    
    if not df.empty:
        filepath = save_data(df)
        
        print(f"\n{'='*60}")
        print("数据获取完成!")
        print(f"{'='*60}")
        print(f"总记录数: {len(df)}")
        print(f"板块数: {df['sector'].nunique()}")
        print(f"日期范围: {df['date'].min()} 至 {df['date'].max()}")
        
        if failed:
            print(f"\n使用备用数据的板块 ({len(failed)}个):")
            for sector in failed:
                print(f"  - {sector}")
        
        print(f"\n数据文件: {filepath}")
        print(f"{'='*60}")
        return True
    else:
        print("数据获取失败")
        return False

if __name__ == '__main__':
    main()