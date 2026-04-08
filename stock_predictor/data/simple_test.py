#!/usr/bin/env python3
"""
简化测试脚本 - 检查AKShare连接
"""
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
import time

def simple_test():
    print("测试AKShare基本功能...")
    
    # 先测试一个简单的函数
    try:
        print("1. 测试获取板块列表...")
        sector_list = ak.stock_board_industry_name_em()
        print(f"   成功获取板块列表，共 {len(sector_list)} 个板块")
        
        # 获取前几个板块名称用于测试
        test_sectors = sector_list['板块名称'].head(3).tolist()
        print(f"   前3个板块: {test_sectors}")
        
        # 测试获取其中一个板块的近期数据
        print(f"\n2. 测试获取 '{test_sectors[0]}' 的近期数据...")
        start_date = (datetime.now() - timedelta(days=5)).strftime('%Y%m%d')
        end_date = datetime.now().strftime('%Y%m%d')
        
        df = ak.stock_board_industry_hist_em(
            symbol=test_sectors[0],
            period="日k",
            start_date=start_date,
            end_date=end_date,
            adjust=""
        )
        
        if df is not None and not df.empty:
            print(f"   成功获取 {test_sectors[0]} 数据: {len(df)} 条记录")
            print(f"   数据列: {list(df.columns)}")
            print(f"   数据预览:\n{df.tail()}")
            return True
        else:
            print(f"   未能获取 {test_sectors[0]} 的数据")
            return False
            
    except Exception as e:
        print(f"   错误: {e}")
        return False

if __name__ == "__main__":
    print("="*50)
    print("AKShare 连接测试")
    print("="*50)
    
    success = simple_test()
    
    if success:
        print("\n✓ AKShare 连接正常")
    else:
        print("\n✗ AKShare 连接存在问题")
        print("\n可能的解决方案:")
        print("- 检查网络连接")
        print("- 更新AKShare: pip install --upgrade akshare")
        print("- 尝试使用代理")
        print("- 稍后再试（可能是服务器临时问题）")