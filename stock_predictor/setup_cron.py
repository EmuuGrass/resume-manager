#!/usr/bin/env python3
"""
Cron 任务配置脚本 - 设置定时运行
"""
import argparse
from datetime import datetime
import os
import sys

# 项目路径
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

def setup_daily_prediction(hour=11, minute=0):
    """设置每日预测任务"""
    
    # 生成 cron 表达式
    cron_expr = f"{minute} {hour} * * 1-5"  # 周一到周五
    
    # 生成命令
    cmd = f"cd {PROJECT_DIR} && python predict.py --push >> logs/predict.log 2>&1"
    
    cron_line = f'{cron_expr} {cmd}'
    
    print("\n" + "="*60)
    print("🕐 Cron 任务配置")
    print("="*60)
    print(f"\n定时规则: 每天 {hour:02d}:{minute:02d} (周一到周五)")
    print(f"执行命令: {cmd}")
    print(f"\nCron 表达式: {cron_expr}")
    print("\n完整 Cron 行:")
    print(cron_line)
    
    print("\n" + "-"*60)
    print("添加方法:")
    print("-"*60)
    print("1. 编辑 crontab:")
    print("   crontab -e")
    print()
    print("2. 添加上面的 cron 行到文件末尾")
    print()
    print("3. 保存并退出")
    print()
    print("4. 验证:")
    print("   crontab -l")
    
    return cron_line

def setup_data_update():
    """设置数据更新任务"""
    
    # 收盘后更新数据
    cron_expr = "35 15 * * 1-5"  # 15:35
    
    cmd = f"cd {PROJECT_DIR} && python -c \"from data.fetcher import DataFetcher; DataFetcher().update_data()\" >> logs/update.log 2>&1"
    
    cron_line = f'{cron_expr} {cmd}'
    
    print("\n" + "="*60)
    print("📊 数据更新任务")
    print("="*60)
    print(f"\n定时规则: 每天 15:35 (周一到周五，收盘后)")
    print(f"执行命令: {cmd}")
    
    return cron_line

def setup_weekly_training():
    """设置每周训练任务"""
    
    # 周日晚上训练
    cron_expr = "0 20 * * 0"  # 周日20:00
    
    cmd = f"cd {PROJECT_DIR} && python train.py --model all --skip-features >> logs/train.log 2>&1"
    
    cron_line = f'{cron_expr} {cmd}'
    
    print("\n" + "="*60)
    print("🔄 模型重训练任务")
    print("="*60)
    print(f"\n定时规则: 每周日 20:00")
    print(f"执行命令: {cmd}")
    
    return cron_line

def generate_cron_file():
    """生成完整的 cron 配置"""
    
    cron_content = f"""# 股票板块预测系统 - Cron 配置
# 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

SHELL=/bin/bash
PATH=/usr/local/bin:/usr/bin:/bin

# 每日收盘后更新数据 (15:35)
35 15 * * 1-5 cd {PROJECT_DIR} && python -c "from data.fetcher import DataFetcher; DataFetcher().update_data()" >> logs/update.log 2>&1

# 每日上午预测 (11:00)
0 11 * * 1-5 cd {PROJECT_DIR} && python predict.py --push >> logs/predict_morning.log 2>&1

# 每日下午预测 (14:00) 
0 14 * * 1-5 cd {PROJECT_DIR} && python predict.py --push >> logs/predict_afternoon.log 2>&1

# 每周日模型重训练 (20:00)
0 20 * * 0 cd {PROJECT_DIR} && python train.py --model all --skip-features >> logs/train.log 2>&1
"""
    
    # 创建 logs 目录
    logs_dir = os.path.join(PROJECT_DIR, 'logs')
    os.makedirs(logs_dir, exist_ok=True)
    
    # 保存配置
    cron_file = os.path.join(PROJECT_DIR, 'cron_config.txt')
    with open(cron_file, 'w') as f:
        f.write(cron_content)
    
    print(f"\n✅ Cron 配置已保存: {cron_file}")
    print("\n内容预览:")
    print("-"*60)
    print(cron_content)
    
    return cron_file

def main():
    parser = argparse.ArgumentParser(description='设置定时任务')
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
        print(f"   cat {cron_file}")
        print()
        print("2. 添加到系统 crontab:")
        print(f"   crontab {cron_file}")
        print()
        print("3. 验证:")
        print("   crontab -l")
        
    else:
        setup_daily_prediction(args.hour, args.minute)
        setup_data_update()
        setup_weekly_training()
        
        print("\n" + "="*60)
        print("💡 提示:")
        print("="*60)
        print("运行以下命令生成完整配置文件:")
        print("  python setup_cron.py --generate-file")

if __name__ == '__main__':
    main()
