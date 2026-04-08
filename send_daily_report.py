#!/usr/bin/env python3
"""
每日行业报告发送脚本
由定时任务触发，自动发送报告到飞书
"""

import subprocess
import os
import sys

def main():
    print("📈 开始执行每日行业报告发送任务...")
    
    # 切换到技能目录
    skill_dir = "/home/admin/clawd/skills/daily-industry-report"
    os.chdir(skill_dir)
    
    # 运行自动发送脚本
    try:
        result = subprocess.run(
            ["./auto_send_report.sh"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True
        )
        
        print("📊 执行结果:")
        print(result.stdout)
        
        if result.stderr:
            print("⚠️  错误信息:")
            print(result.stderr)
            
        if result.returncode == 0:
            print("✅ 任务执行成功")
            return True
        else:
            print(f"❌ 任务执行失败，返回码: {result.returncode}")
            return False
            
    except Exception as e:
        print(f"❌ 执行异常: {str(e)}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)