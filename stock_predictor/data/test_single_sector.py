#!/usr/bin/env python3
"""
测试单个板块数据获取 - 用于诊断网络连接问题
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


def test_single_sector_connection():
    """测试单个板块的数据获取"""
    sector_name = '半导体'  # 测试用的板块名称
    start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')  # 只获取一周数据
    end_date = datetime.now().strftime('%Y-%m-%d')
    
    print(f"正在测试 {sector_name} 数据获取...")
    print(f"日期范围: {start_date} 到 {end_date}")
    
    max_retries = 5
    for attempt in range(max_retries):
        try:
            print(f"尝试 {attempt + 1}/{max_retries}...")
            
            # 尝试获取数据
            df = ak.stock_board_industry_hist_em(
                symbol=sector_name,
                period="日k",
                start_date=start_date,
                end_date=end_date,
                adjust=""
            )
            
            if df is not None and not df.empty:
                print(f"[SUCCESS] 成功获取 {sector_name} 数据: {len(df)} 条记录")
                print(f"数据预览:")
                print(df.head())
                
                # 保存测试数据
                test_file = DATA_DIR / 'test_sector_data.csv'
                df['sector'] = sector_name
                df.to_csv(test_file, index=False, encoding='utf-8-sig')
                print(f"测试数据已保存到: {test_file}")
                
                return True
            else:
                print(f"警告: {sector_name} 没有返回数据")
                
        except Exception as e:
            print(f"尝试 {attempt + 1} 失败: {str(e)}")
            if "Connection" in str(e) or "timeout" in str(e).lower():
                print(f"网络连接问题，等待 {(attempt + 1) * 3} 秒后重试...")
                time.sleep((attempt + 1) * 3)
            elif attempt == max_retries - 1:
                print(f"所有尝试都失败了，错误: {e}")
                return False
            else:
                print(f"等待 {(attempt + 1) * 2} 秒后重试...")
                time.sleep((attempt + 1) * 2)
    
    return False


def main():
    print("="*60)
    print("单个板块数据获取测试")
    print("="*60)
    
    success = test_single_sector_connection()
    
    if success:
        print("\n[SUCCESS] 网络连接测试通过！")
        print("可以继续使用完整版数据获取脚本")
    else:
        print("\n[FAILURE] 网络连接测试失败！")
        print("\n可能的解决方案:")
        print("1. 检查网络连接是否正常")
        print("2. 检查防火墙设置")
        print("3. 可能需要使用代理访问数据源")
        print("4. 更新AKShare库: pip install --upgrade akshare")
        print("5. 稍后再试，可能是数据源临时不可用")
    
    return success


if __name__ == '__main__':
    main()