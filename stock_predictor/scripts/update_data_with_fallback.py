#!/usr/bin/env python3
"""
数据更新脚本 - 先尝试获取真实数据，失败时使用备用数据
"""
import os
import sys
import subprocess
import time
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def update_data_with_fallback():
    print(f"开始更新数据...")
    
    # 尝试使用真实数据获取
    try:
        print("尝试获取真实数据...")
        result = subprocess.run([
            sys.executable, 
            str(project_root / "data" / "fetch_real_improved.py")
        ], timeout=300)  # 5分钟超时
        
        if result.returncode == 0:
            print("✓ 真实数据获取成功")
            # 使用真实数据进行预测
            subprocess.run([
                sys.executable,
                str(project_root / "predict.py"),
                "--data", "data/raw/sector_data_real.csv",
                "--push"
            ])
        else:
            print("✗ 真实数据获取失败，使用备用数据")
            use_fallback_data()
            
    except subprocess.TimeoutExpired:
        print("✗ 真实数据获取超时，使用备用数据")
        use_fallback_data()
    except Exception as e:
        print(f"✗ 数据获取出错: {e}，使用备用数据")
        use_fallback_data()

def use_fallback_data():
    """使用备用数据进行预测"""
    print("使用备用数据进行预测...")
    subprocess.run([
        sys.executable,
        str(project_root / "predict.py"),
        "--data", "data/raw/sector_data_fallback.csv",
        "--push"
    ])

if __name__ == "__main__":
    update_data_with_fallback()
