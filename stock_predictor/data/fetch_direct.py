#!/usr/bin/env python3
"""
直接调用东方财富API获取板块数据
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import requests
import time
import json
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 从config.py导入板块配置
import sys
sys.path.insert(0, str(PROJECT_ROOT))
try:
    from config import SECTORS
    logger.info(f"从config.py导入{len(SECTORS)}个板块")
except ImportError:
    # 备用板块配置
    SECTORS = {
        '半导体': 'BK0429',
        '芯片': 'BK0539', 
        '人工智能': 'BK0559',
        '软件': 'BK0718',
        '通信设备': 'BK0448',
        '白酒': 'BK0896',
        '食品饮料': 'BK0438',
        '家电': 'BK0455',
        '医药': 'BK0465',
        '医疗器械': 'BK0738',
        '煤炭': 'BK0430',
        '钢铁': 'BK0479',
        '有色金属': 'BK0478',
        '化工': 'BK0482',
        '建材': 'BK0473',
        '银行': 'BK0475',
        '保险': 'BK0474',
        '证券': 'BK0473',
        '地产': 'BK0451',
        '光伏': 'BK0532',
        '锂电池': 'BK0577',
        '储能': 'BK0748',
        '风电': 'BK0591',
        '新能源车': 'BK0900',
        '汽车': 'BK0481',
        '机械': 'BK0440',
        '军工': 'BK0490',
        '电子': 'BK0497',
    }
    logger.info(f"使用备用板块配置: {len(SECTORS)}个板块")

def fetch_sector_data(sector_code, sector_name, days=30):
    """获取板块数据"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # 东方财富板块K线数据API
        # 格式: http://push2his.eastmoney.com/api/qt/stock/kline/get?secid=90.BK0429&fields1=f1&fields2=f51,f52,f53,f54,f55,f56,f57,f58&klt=101&fqt=1&beg=20240101&end=20240210
        
        # 构建URL
        url = "http://push2his.eastmoney.com/api/qt/stock/kline/get"
        
        params = {
            'secid': f"90.{sector_code}",  # 90表示板块
            'fields1': 'f1',
            'fields2': 'f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61',  # 日期,开盘,收盘,最高,最低,成交量,成交额,振幅,涨跌幅,涨跌额,换手率
            'klt': '101',  # 日K线
            'fqt': '1',    # 前复权
            'beg': start_date.strftime('%Y%m%d'),
            'end': end_date.strftime('%Y%m%d'),
            'lmt': '1000',  # 限制条数
        }
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': 'http://quote.eastmoney.com/',
            'Accept': 'application/json, text/plain, */*',
        }
        
        logger.info(f"获取 {sector_name}({sector_code}) 数据...")
        response = requests.get(url, params=params, headers=headers, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get('rc') == 0 and data.get('data'):
                klines = data['data'].get('klines', [])
                
                if not klines:
                    logger.warning(f"{sector_name}: 无K线数据")
                    return None
                
                records = []
                for kline in klines:
                    parts = kline.split(',')
                    if len(parts) >= 7:
                        record = {
                            'date': parts[0],  # 日期
                            'open': float(parts[1]) if parts[1] else 0,
                            'close': float(parts[2]) if parts[2] else 0,
                            'high': float(parts[3]) if parts[3] else 0,
                            'low': float(parts[4]) if parts[4] else 0,
                            'volume': float(parts[5]) if parts[5] else 0,
                            'amount': float(parts[6]) if parts[6] else 0,
                        }
                        if len(parts) > 7:
                            record['pct_change'] = float(parts[8]) if parts[8] else 0
                        records.append(record)
                
                df = pd.DataFrame(records)
                if not df.empty:
                    df['date'] = pd.to_datetime(df['date'])
                    df['sector'] = sector_name
                    df = df.sort_values('date').reset_index(drop=True)
                    
                    # 计算涨跌幅（如果API没有提供）
                    if 'pct_change' not in df.columns:
                        df['pct_change'] = df['close'].pct_change() * 100
                    
                    logger.info(f"{sector_name}: 获取到 {len(df)} 条记录")
                    return df
                else:
                    logger.warning(f"{sector_name}: 数据解析为空")
                    return None
            else:
                logger.warning(f"{sector_name}: API返回错误: {data.get('message', '未知错误')}")
                return None
        else:
            logger.warning(f"{sector_name}: HTTP {response.status_code}")
            return None
            
    except Exception as e:
        logger.error(f"{sector_name}: {e}")
        return None

def generate_fallback_data(sector_name, days=30):
    """生成备用数据"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days-1)
    
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    dates = [d for d in dates if d.weekday() < 5]  # 过滤周末
    
    # 为不同板块设置不同的基础价格和波动性
    sector_params = {
        '半导体': {'base': 150, 'vol': 0.03},
        '芯片': {'base': 120, 'vol': 0.025},
        '人工智能': {'base': 100, 'vol': 0.035},
        '白酒': {'base': 200, 'vol': 0.02},
        '医药': {'base': 80, 'vol': 0.015},
        '新能源车': {'base': 90, 'vol': 0.04},
        '光伏': {'base': 70, 'vol': 0.03},
        '银行': {'base': 50, 'vol': 0.01},
        '证券': {'base': 60, 'vol': 0.025},
    }
    
    params = sector_params.get(sector_name, {'base': 100, 'vol': 0.02})
    base_price = params['base']
    volatility = params['vol']
    
    returns = np.random.randn(len(dates)) * volatility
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
        'volume': [1000000 + np.random.randn() * 200000 for _ in range(len(prices))],
        'amount': [p * v for p, v in zip(prices, [1000000 + np.random.randn() * 200000 for _ in range(len(prices))])]
    })
    
    return df

def fetch_all_data(days=30):
    """获取所有板块数据"""
    all_data = []
    failed_sectors = []
    success_sectors = []
    
    for sector_name, sector_code in SECTORS.items():
        logger.info(f"处理板块: {sector_name} ({sector_code})")
        
        # 尝试获取真实数据
        df = fetch_sector_data(sector_code, sector_name, days)
        
        if df is None or df.empty:
            logger.warning(f"{sector_name}: 获取真实数据失败，使用备用数据")
            df = generate_fallback_data(sector_name, days)
            failed_sectors.append(sector_name)
        else:
            success_sectors.append(sector_name)
        
        if df is not None and not df.empty:
            df['sector'] = sector_name
            if 'pct_change' not in df.columns:
                df['pct_change'] = df['close'].pct_change() * 100
            all_data.append(df)
        
        time.sleep(0.5)  # 避免请求过快
    
    if all_data:
        combined = pd.concat(all_data, ignore_index=True)
        return combined, success_sectors, failed_sectors
    else:
        return pd.DataFrame(), [], []

def save_data(df, filename='sector_data_direct.csv'):
    """保存数据"""
    filepath = DATA_DIR / filename
    
    if filepath.exists():
        existing_df = pd.read_csv(filepath)
        combined_df = pd.concat([existing_df, df], ignore_index=True)
        combined_df = combined_df.drop_duplicates(subset=['date', 'sector'], keep='last')
        combined_df.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"数据已更新: {filepath} (原{len(existing_df)}条 + 新{len(df)}条 -> 总{len(combined_df)}条)")
    else:
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"数据已保存: {filepath}")
    
    return filepath

def main():
    print(f"\n{'='*60}")
    print("股票板块数据获取 (直接API版)")
    print(f"{'='*60}")
    print("数据源: 东方财富直接API + 备用数据生成")
    print(f"{'='*60}\n")
    
    days = 30  # 获取30天数据
    
    df, success, failed = fetch_all_data(days)
    
    if not df.empty:
        filepath = save_data(df)
        
        print(f"\n{'='*60}")
        print("数据获取完成!")
        print(f"{'='*60}")
        print(f"总记录数: {len(df)}")
        print(f"板块数: {df['sector'].nunique()}")
        print(f"日期范围: {df['date'].min()} 至 {df['date'].max()}")
        
        if success:
            print(f"\n成功获取真实数据的板块 ({len(success)}个):")
            for sector in success[:10]:  # 只显示前10个
                print(f"  ✓ {sector}")
            if len(success) > 10:
                print(f"  ... 还有{len(success)-10}个")
        
        if failed:
            print(f"\n使用备用数据的板块 ({len(failed)}个):")
            for sector in failed[:10]:  # 只显示前10个
                print(f"  ⚠ {sector}")
            if len(failed) > 10:
                print(f"  ... 还有{len(failed)-10}个")
        
        print(f"\n数据文件: {filepath}")
        print(f"{'='*60}")
        
        # 显示数据示例
        print(f"\n数据示例:")
        print(df[['date', 'sector', 'close', 'pct_change']].head(10).to_string(index=False))
        
        return True
    else:
        print("数据获取失败")
        return False

if __name__ == '__main__':
    main()