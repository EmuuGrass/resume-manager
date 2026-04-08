#!/usr/bin/env python3
"""
小红书每日收盘总结
专门为18:30收盘总结优化的版本
"""

import sys
import os
import json
from datetime import datetime
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from xiaohongshu_content_generator import XiaohongshuContentGenerator

class DailySummaryGenerator:
    """每日收盘总结生成器"""
    
    def __init__(self):
        self.generator = XiaohongshuContentGenerator()
        self.today = datetime.now().strftime("%Y-%m-%d")
        self.content_dir = "/home/admin/clawd/xiaohongshu_contents"
        
        # 确保目录存在
        if not os.path.exists(self.content_dir):
            os.makedirs(self.content_dir, exist_ok=True)
    
    def generate_closing_summary(self):
        """生成收盘总结内容"""
        print("=" * 60)
        print(f"📊 生成 {self.today} 收盘总结")
        print("=" * 60)
        
        # 生成内容
        content = self.generator.generate_content(use_real_data=True)
        
        if not content:
            print("❌ 内容生成失败")
            return False
        
        # 添加收盘总结的特别说明
        closing_note = f"\n\n📌 本文为{self.today}收盘总结，数据截止至18:30"
        content = content.replace("#投资分析", f"{closing_note}\n\n#投资分析")
        
        # 保存内容
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"xiaohongshu_daily_{timestamp}.txt"
        filepath = os.path.join(self.content_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"✅ 内容已保存到: {filepath}")
            print(f"📝 字数: {len(content)}")
            print(f"🏷️  话题标签: {content.count('#')}个")
            
            # 显示内容预览
            print("\n" + "=" * 60)
            print("内容预览:")
            print("=" * 60)
            
            # 显示前20行
            lines = content.split('\n')
            for i, line in enumerate(lines[:25]):
                if i < 25:
                    print(line)
                else:
                    print("...")
                    break
            
            print("=" * 60)
            
            # 更新状态文件
            self.update_status(filepath, True)
            
            return True
            
        except Exception as e:
            print(f"❌ 保存失败: {e}")
            self.update_status(None, False)
            return False
    
    def update_status(self, filepath, success):
        """更新状态"""
        status_file = "/home/admin/clawd/xiaohongshu_daily_status.json"
        
        try:
            if os.path.exists(status_file):
                with open(status_file, 'r', encoding='utf-8') as f:
                    status = json.load(f)
            else:
                status = {
                    "total_generated": 0,
                    "success_count": 0,
                    "last_success_date": "",
                    "last_file": "",
                    "history": []
                }
            
            status["total_generated"] += 1
            
            if success:
                status["success_count"] += 1
                status["last_success_date"] = self.today
                status["last_file"] = filepath
            
            # 添加历史记录
            history_entry = {
                "date": self.today,
                "time": datetime.now().strftime("%H:%M:%S"),
                "success": success,
                "file": filepath if success else None
            }
            status["history"].append(history_entry)
            
            # 只保留最近30条记录
            if len(status["history"]) > 30:
                status["history"] = status["history"][-30:]
            
            with open(status_file, 'w', encoding='utf-8') as f:
                json.dump(status, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            print(f"⚠️  更新状态失败: {e}")
    
    def show_status(self):
        """显示状态"""
        status_file = "/home/admin/clawd/xiaohongshu_daily_status.json"
        
        print("=" * 60)
        print("小红书每日总结状态")
        print("=" * 60)
        
        if os.path.exists(status_file):
            try:
                with open(status_file, 'r', encoding='utf-8') as f:
                    status = json.load(f)
                
                print(f"📅 最后成功日期: {status.get('last_success_date', '无')}")
                print(f"📊 总生成次数: {status.get('total_generated', 0)}")
                print(f"✅ 成功次数: {status.get('success_count', 0)}")
                print(f"📁 最后文件: {status.get('last_file', '无')}")
                
                # 显示最近文件
                if os.path.exists(self.content_dir):
                    files = sorted([f for f in os.listdir(self.content_dir) 
                                  if f.startswith('xiaohongshu_daily_') and f.endswith('.txt')])
                    
                    if files:
                        print(f"\n📋 最近生成的文件 ({len(files)}个):")
                        for i, file in enumerate(files[-5:], 1):
                            filepath = os.path.join(self.content_dir, file)
                            if os.path.exists(filepath):
                                size = os.path.getsize(filepath)
                                with open(filepath, 'r', encoding='utf-8') as f:
                                    first_line = f.readline().strip()
                                print(f"  {i}. {file} ({size/1024:.1f}KB)")
                                print(f"     标题: {first_line[:40]}...")
                
            except Exception as e:
                print(f"❌ 读取状态失败: {e}")
        else:
            print("暂无状态记录")
        
        print("\n⚙️  配置信息:")
        print(f"  内容目录: {self.content_dir}")
        print(f"  生成时间: 每天18:30")
        print(f"  发布方式: 文件方式（手动复制发布）")
        print(f"  数据来源: 东方财富实时数据")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='小红书每日收盘总结')
    parser.add_argument('--status', action='store_true', help='显示状态')
    parser.add_argument('--test', action='store_true', help='测试模式')
    
    args = parser.parse_args()
    
    generator = DailySummaryGenerator()
    
    if args.status:
        generator.show_status()
        return
    
    if args.test:
        print("🧪 测试模式 - 生成预览")
        content = generator.generator.generate_content(use_real_data=True)
        if content:
            print("\n生成的内容预览（前300字）:")
            print("-" * 50)
            print(content[:300] + "..." if len(content) > 300 else content)
            print("-" * 50)
        return
    
    # 正常生成
    success = generator.generate_closing_summary()
    
    if success:
        print("\n🎉 收盘总结生成完成！")
        print("\n📱 手动发布步骤:")
        print("1. 打开小红书APP")
        print("2. 点击底部'+' → '发布笔记'")
        print("3. 复制上面生成的内容")
        print("4. 添加相关图片（可选）")
        print("5. 点击发布")
        print(f"\n💡 内容文件位置: {generator.content_dir}/")
        sys.exit(0)
    else:
        print("\n❌ 生成失败")
        sys.exit(1)

if __name__ == "__main__":
    main()