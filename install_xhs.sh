#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书自动发布系统 - 安装测试脚本
"""

import subprocess
import sys
import os


def run_command(cmd, description):
    """运行命令并显示结果"""
    print(f"\n{'='*60}")
    print(f"📦 {description}")
    print(f"{'='*60}")
    print(f"$ {cmd}")
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        
        if result.returncode == 0:
            print(f"✅ {description} 成功")
            return True
        else:
            print(f"❌ {description} 失败 (exit code: {result.returncode})")
            return False
    except Exception as e:
        print(f"❌ 执行失败: {e}")
        return False


def main():
    print("\n" + "="*60)
    print("🚀 小红书自动发布系统 - 安装测试")
    print("="*60)
    
    # 1. 检查 Python 版本
    print(f"\nPython 版本: {sys.version}")
    if sys.version_info < (3, 8):
        print("❌ Python 版本需要 >= 3.8")
        return False
    print("✅ Python 版本符合要求")
    
    # 2. 安装 Python 包
    packages = ["playwright", "schedule"]
    for pkg in packages:
        run_command(f"pip install {pkg}", f"安装 {pkg}")
    
    # 3. 安装 Playwright 浏览器
    run_command("playwright install chromium", "安装 Chromium 浏览器")
    
    # 4. 检查脚本文件
    print(f"\n{'='*60}")
    print("📁 检查脚本文件")
    print(f"{'='*60}")
    
    scripts = [
        "xiaohongshu_poster.py",
        "xiaohongshu_scheduler.py",
        "XIAOHONGSHU_GUIDE.md"
    ]
    
    all_exist = True
    for script in scripts:
        if os.path.exists(script):
            size = os.path.getsize(script)
            print(f"✅ {script} ({size} bytes)")
        else:
            print(f"❌ {script} 不存在")
            all_exist = False
    
    # 5. 创建必要的目录
    print(f"\n{'='*60}")
    print("📂 创建必要目录")
    print(f"{'='*60}")
    
    dirs = ["logs", "xhs_images", "xhs_videos"]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        print(f"✅ 目录已创建: {d}")
    
    # 6. 打印使用说明
    print(f"\n{'='*60}")
    print("🎉 安装完成！")
    print(f"{'='*60}")
    
    print("""
快速开始：

1. 测试登录（首次需要扫码）：
   python xiaohongshu_poster.py --type image --title "测试" --content "测试内容" --images test.jpg

2. 添加定时任务：
   python xiaohongshu_scheduler.py add \
       --type image \
       --title "早安" \
       --content "早安问候" \
       --files test.jpg \
       --schedule "2026-02-13 08:00"

3. 查看任务列表：
   python xiaohongshu_scheduler.py list

4. 执行所有待发布任务：
   python xiaohongshu_scheduler.py run

5. 启动定时调度器：
   python xiaohongshu_scheduler.py scheduler --headless

详细文档请查看: XIAOHONGSHU_GUIDE.md
""")
    
    return True


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
