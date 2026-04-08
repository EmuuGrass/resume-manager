#!/usr/bin/env python3
"""
改进的 Cron 任务配置脚本 - 设置定时运行（包含备用数据方案）
"""
import argparse
from datetime import datetime
import os
import sys
import subprocess

# 项目路径
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

def setup_daily_prediction(hour=11, minute=0):
    """设置每日预测任务"""
    
    # 生成 cron 表达式
    cron_expr = f"{minute} {hour} * * 1-5"  # 周一到周五
    
    # 使用备用数据的预测命令
    cmd = f"cd {PROJECT_DIR} && python predict.py --push --data data/raw/sector_data_fallback.csv >> logs/predict.log 2>&1"
    
    cron_line = f'{cron_expr} {cmd}'
    
    print("\n" + "="*60)
    print("🕐 每日预测任务配置")
    print("="*60)
    print(f"\n定时规则: 每天 {hour:02d}:{minute:02d} (周一到周五)")
    print(f"执行命令: {cmd}")
    print(f"\nCron 表达式: {cron_expr}")
    print("\n完整 Cron 行:")
    print(cron_line)
    
    return cron_line

def setup_data_update_with_fallback():
    """设置数据更新任务（带备用方案）"""
    
    # 收盘后更新数据
    cron_expr = "35 15 * * 1-5"  # 15:35
    
    # 创建一个脚本来尝试真实数据，失败时使用备用数据
    update_script = os.path.join(PROJECT_DIR, 'scripts', 'update_data_with_fallback.py')
    os.makedirs(os.path.join(PROJECT_DIR, 'scripts'), exist_ok=True)
    
    script_content = '''#!/usr/bin/env python3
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
'''
    
    with open(update_script, 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    cmd = f"cd {PROJECT_DIR} && python scripts/update_data_with_fallback.py >> logs/update.log 2>&1"
    
    cron_line = f'{cron_expr} {cmd}'
    
    print("\n" + "="*60)
    print("📊 数据更新任务配置")
    print("="*60)
    print(f"\n定时规则: 每天 15:35 (周一到周五，收盘后)")
    print(f"执行命令: {cmd}")
    print(f"\nCron 表达式: {cron_expr}")
    
    return cron_line

def setup_weekly_training():
    """设置每周训练任务"""
    
    # 周日晚上训练
    cron_expr = "0 20 * * 0"  # 周日20:00
    
    cmd = f"cd {PROJECT_DIR} && python train.py --model all --data data/raw/sector_data_fallback.csv --skip-features >> logs/train.log 2>&1"
    
    cron_line = f'{cron_expr} {cmd}'
    
    print("\n" + "="*60)
    print("🔄 模型重训练任务")
    print("="*60)
    print(f"\n定时规则: 每周日 20:00")
    print(f"执行命令: {cmd}")
    
    return cron_line

def generate_cron_file():
    """生成完整的 cron 配置"""
    
    # 创建脚本目录
    scripts_dir = os.path.join(PROJECT_DIR, 'scripts')
    os.makedirs(scripts_dir, exist_ok=True)
    
    # 创建数据更新脚本
    update_script = os.path.join(scripts_dir, 'update_data_with_fallback.py')
    script_content = '''#!/usr/bin/env python3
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
'''
    
    with open(update_script, 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    cron_content = f'''# 股票板块预测系统 - Cron 配置（改进版）
# 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
# 包含备用数据方案，确保即使网络问题也能正常运行

SHELL=/bin/bash
PATH=/usr/local/bin:/usr/bin:/bin

# 每日收盘后更新数据 (15:35) - 使用备用方案
35 15 * * 1-5 cd {PROJECT_DIR} && python scripts/update_data_with_fallback.py >> logs/update.log 2>&1

# 每日上午预测 (11:00) - 使用备用数据确保稳定运行
0 11 * * 1-5 cd {PROJECT_DIR} && python predict.py --data data/raw/sector_data_fallback.csv --push >> logs/predict_morning.log 2>&1

# 每日下午预测 (14:00) - 使用备用数据确保稳定运行
0 14 * * 1-5 cd {PROJECT_DIR} && python predict.py --data data/raw/sector_data_fallback.csv --push >> logs/predict_afternoon.log 2>&1

# 每周日模型重训练 (20:00) - 使用备用数据
0 20 * * 0 cd {PROJECT_DIR} && python train.py --model all --data data/raw/sector_data_fallback.csv --skip-features >> logs/train.log 2>&1
'''
    
    # 创建 logs 目录
    logs_dir = os.path.join(PROJECT_DIR, 'logs')
    os.makedirs(logs_dir, exist_ok=True)
    
    # 保存配置
    cron_file = os.path.join(PROJECT_DIR, 'cron_config_improved.txt')
    with open(cron_file, 'w', encoding='utf-8') as f:
        f.write(cron_content)
    
    print(f"\n✅ 改进版 Cron 配置已保存: {cron_file}")
    print("\n内容预览:")
    print("-"*60)
    print(cron_content)
    
    return cron_file

def main():
    parser = argparse.ArgumentParser(description='设置定时任务（改进版）')
    parser.add_argument('--hour', type=int, default=11,
                       help='预测时间(小时)')
    parser.add_argument('--minute', type=int, default=0,
                       help='预测时间(分钟)')
    parser.add_argument('--generate-file', action='store_true',
                       help='生成完整配置文件')
    
    args = parser.parse_args()
    
    if args.generate_file:
        cron_file = generate_cron_file()
        
        print("\n" + "="*60)
        print("📋 安装步骤:")
        print("="*60)
        print(f"1. 查看生成的配置文件:")
        print(f"   type {cron_file}")  # Windows命令
        print()
        print("2. 添加到系统计划任务（Windows）或crontab（Linux/Mac）:")
        print("   对于Windows，需要使用任务计划程序导入或手动设置")
        print("   对于Linux/Mac，使用: crontab " + cron_file)
        print()
        print("3. 验证任务是否设置成功")
        
    else:
        setup_daily_prediction(args.hour, args.minute)
        setup_data_update_with_fallback()
        setup_weekly_training()
        
        print("\n" + "="*60)
        print("💡 提示:")
        print("="*60)
        print("运行以下命令生成完整配置文件:")
        print("  python setup_cron_improved.py --generate-file")
        print()
        print("这个改进版配置:")
        print("- 包含备用数据方案，网络问题时自动切换")
        print("- 数据更新失败时不会影响预测服务")
        print("- 使用模拟数据确保预测系统持续可用")

if __name__ == '__main__':
    main()