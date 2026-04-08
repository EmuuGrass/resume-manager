#!/usr/bin/env python3
"""
一键发布到小红书
简化版脚本，用于cron任务调用
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from xiaohongshu_publisher import XiaohongshuPublisher

def main():
    """主函数"""
    print("=" * 50)
    print("小红书一键发布")
    print("=" * 50)
    
    try:
        # 创建发布器
        publisher = XiaohongshuPublisher()
        
        # 发布内容
        success = publisher.publish()
        
        if success:
            print("\n✅ 小红书发布任务完成！")
            return 0
        else:
            print("\n⚠️  发布任务完成，但可能需要手动操作")
            return 1
            
    except Exception as e:
        print(f"\n❌ 发布任务失败: {e}")
        import traceback
        traceback.print_exc()
        return 2

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)