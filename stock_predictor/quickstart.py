#!/usr/bin/env python3
"""
快速开始脚本 - 一键运行完整流程
"""
import subprocess
import sys
from pathlib import Path

def run_command(cmd, description):
    """运行命令并打印结果"""
    print(f"\n{'='*60}")
    print(f"步骤: {description}")
    print(f"命令: {cmd}")
    print('='*60)
    
    result = subprocess.run(cmd, shell=True)
    if result.returncode != 0:
        print(f"❌ 步骤失败: {description}")
        return False
    print(f"✅ 步骤完成: {description}")
    return True

def main():
    """主流程"""
    print("\n" + "="*60)
    print("🚀 股票板块预测系统 - 快速开始")
    print("="*60)
    
    # 1. 安装依赖
    if not run_command("pip install -r requirements.txt", "安装依赖"):
        return
    
    # 2. 下载数据
    print("\n提示: 下载数据可能需要几分钟，请耐心等待...")
    cmd = 'python -c "from data.fetcher import DataFetcher; DataFetcher().download_all_data()"'
    if not run_command(cmd, "下载历史数据"):
        return
    
    # 3. 训练模型
    print("\n提示: 训练模型可能需要较长时间...")
    if not run_command("python train.py --model all", "训练所有模型"):
        return
    
    # 4. 回测验证
    print("\n提示: 运行回测验证策略效果...")
    if not run_command("python backtest_run.py --start 20230101 --end 20241231", "回测验证"):
        return
    
    # 5. 生成今日预测
    print("\n提示: 生成今日板块预测...")
    if not run_command("python predict.py", "生成预测"):
        return
    
    print("\n" + "="*60)
    print("✅ 所有步骤完成！")
    print("="*60)
    print("\n接下来你可以:")
    print("  1. 查看预测结果")
    print("  2. 配置定时任务: python setup_cron.py")
    print("  3. 推送预测: python predict.py --push")

if __name__ == '__main__':
    main()
