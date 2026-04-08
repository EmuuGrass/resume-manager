#!/usr/bin/env python3
"""
小红书发布器 - 支持多种发布方式
1. API方式（如果有官方API）
2. Web自动化方式（使用Selenium）
3. 手动发布（生成内容文件）
"""

import os
import sys
import json
import time
from datetime import datetime
from xiaohongshu_content_generator import XiaohongshuContentGenerator

class XiaohongshuPublisher:
    """小红书发布器"""
    
    def __init__(self, config_file=None):
        self.config = self.load_config(config_file)
        self.generator = XiaohongshuContentGenerator()
        self.today = datetime.now().strftime("%Y-%m-%d")
        
        # 发布状态记录
        self.status_file = "/home/admin/clawd/xiaohongshu_status.json"
        self.status = self.load_status()
    
    def load_config(self, config_file=None):
        """加载配置"""
        default_config = {
            "publish_method": "file",  # file, api, selenium
            "use_real_data": True,
            "save_content": True,
            "content_dir": "/home/admin/clawd/xiaohongshu_contents",
            "log_dir": "/home/admin/clawd/logs",
            
            # API配置（如果有）
            "api_config": {
                "enabled": False,
                "api_url": "",
                "api_key": "",
                "secret_key": ""
            },
            
            # Selenium配置（如果需要Web自动化）
            "selenium_config": {
                "enabled": False,
                "driver_path": "",
                "headless": True,
                "username": "",
                "password": ""
            }
        }
        
        if config_file and os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
                    print(f"✅ 已加载配置文件: {config_file}")
            except Exception as e:
                print(f"❌ 加载配置文件失败: {e}")
        
        return default_config
    
    def load_status(self):
        """加载发布状态"""
        if os.path.exists(self.status_file):
            try:
                with open(self.status_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        
        return {
            "last_publish_date": "",
            "publish_count": 0,
            "success_count": 0,
            "fail_count": 0,
            "history": []
        }
    
    def save_status(self):
        """保存发布状态"""
        try:
            with open(self.status_file, 'w', encoding='utf-8') as f:
                json.dump(self.status, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ 保存状态失败: {e}")
    
    def ensure_dirs(self):
        """确保目录存在"""
        dirs = [
            self.config["content_dir"],
            self.config["log_dir"],
            os.path.dirname(self.status_file)
        ]
        
        for dir_path in dirs:
            if dir_path and not os.path.exists(dir_path):
                os.makedirs(dir_path, exist_ok=True)
    
    def generate_content(self):
        """生成内容"""
        print("📝 正在生成小红书内容...")
        
        try:
            content = self.generator.generate_content(
                use_real_data=self.config["use_real_data"]
            )
            
            if not content:
                print("❌ 内容生成失败")
                return None
            
            print(f"✅ 内容生成成功，字数: {len(content)}")
            return content
            
        except Exception as e:
            print(f"❌ 内容生成异常: {e}")
            return None
    
    def save_content_to_file(self, content):
        """保存内容到文件"""
        if not self.config["save_content"]:
            return None
        
        self.ensure_dirs()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"xiaohongshu_{timestamp}.txt"
        filepath = os.path.join(self.config["content_dir"], filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"💾 内容已保存到: {filepath}")
            return filepath
            
        except Exception as e:
            print(f"❌ 保存内容文件失败: {e}")
            return None
    
    def publish_via_api(self, content):
        """通过API发布（需要配置API信息）"""
        print("🔗 尝试通过API发布...")
        
        api_config = self.config["api_config"]
        
        if not api_config["enabled"]:
            print("❌ API发布未启用，请检查配置")
            return False
        
        if not api_config["api_url"] or not api_config["api_key"]:
            print("❌ API配置不完整")
            return False
        
        try:
            # 这里需要根据小红书API的具体要求实现
            # 以下为示例代码
            print("⚠️  API发布功能需要根据小红书官方API文档实现")
            print("📋 建议先使用文件方式，然后手动发布")
            
            # 示例API调用
            # headers = {
            #     "Authorization": f"Bearer {api_config['api_key']}",
            #     "Content-Type": "application/json"
            # }
            # 
            # payload = {
            #     "content": content,
            #     "title": content.split('\n')[0] if content else "",
            #     "tags": self.extract_hashtags(content)
            # }
            # 
            # response = requests.post(
            #     api_config["api_url"],
            #     headers=headers,
            #     json=payload,
            #     timeout=30
            # )
            # 
            # if response.status_code == 200:
            #     print("✅ API发布成功")
            #     return True
            # else:
            #     print(f"❌ API发布失败: {response.status_code}")
            #     return False
            
            return False
            
        except Exception as e:
            print(f"❌ API发布异常: {e}")
            return False
    
    def publish_via_selenium(self, content):
        """通过Selenium Web自动化发布"""
        print("🌐 尝试通过Web自动化发布...")
        
        selenium_config = self.config["selenium_config"]
        
        if not selenium_config["enabled"]:
            print("❌ Selenium发布未启用")
            return False
        
        if not selenium_config["username"] or not selenium_config["password"]:
            print("❌ 需要配置小红书账号和密码")
            return False
        
        try:
            print("⚠️  Web自动化发布功能需要安装Selenium和浏览器驱动")
            print("📋 建议先使用文件方式，然后手动发布")
            
            # 这里需要实现Selenium自动化发布逻辑
            # 包括：登录、发布内容、添加标签等
            
            return False
            
        except Exception as e:
            print(f"❌ Selenium发布异常: {e}")
            return False
    
    def publish_via_file(self, content):
        """通过文件方式（生成内容文件，手动发布）"""
        print("📄 使用文件方式...")
        
        # 保存内容到文件
        filepath = self.save_content_to_file(content)
        
        if filepath:
            print(f"✅ 内容文件已生成: {filepath}")
            print("\n📱 手动发布步骤:")
            print("1. 打开小红书APP")
            print("2. 点击底部中间的'+'号")
            print("3. 选择'发布笔记'")
            print("4. 复制文件中的内容")
            print("5. 添加相关图片（可选）")
            print("6. 发布")
            print(f"\n💡 内容文件位置: {filepath}")
            return True
        else:
            print("❌ 生成内容文件失败")
            return False
    
    def extract_hashtags(self, content):
        """提取话题标签"""
        import re
        hashtags = re.findall(r'#([^\s#]+)', content)
        return hashtags
    
    def update_status(self, success=True, method="file"):
        """更新发布状态"""
        today_str = self.today
        
        # 如果是新的一天，重置每日计数
        if self.status["last_publish_date"] != today_str:
            self.status["last_publish_date"] = today_str
        
        # 更新计数
        self.status["publish_count"] += 1
        if success:
            self.status["success_count"] += 1
        else:
            self.status["fail_count"] += 1
        
        # 添加历史记录
        history_entry = {
            "date": today_str,
            "time": datetime.now().strftime("%H:%M:%S"),
            "method": method,
            "success": success,
            "timestamp": time.time()
        }
        self.status["history"].append(history_entry)
        
        # 只保留最近100条记录
        if len(self.status["history"]) > 100:
            self.status["history"] = self.status["history"][-100:]
        
        # 保存状态
        self.save_status()
        
        # 打印状态
        print(f"\n📊 发布状态:")
        print(f"  今日发布: {self.status['publish_count']}次")
        print(f"  成功: {self.status['success_count']}次")
        print(f"  失败: {self.status['fail_count']}次")
        print(f"  最后发布: {self.status['last_publish_date']}")
    
    def publish(self, content=None):
        """发布内容"""
        print("=" * 50)
        print("小红书发布器 v1.0")
        print("=" * 50)
        
        # 生成内容（如果没有提供）
        if not content:
            content = self.generate_content()
            if not content:
                print("❌ 无法生成内容，发布终止")
                return False
        
        # 确保目录存在
        self.ensure_dirs()
        
        # 根据配置选择发布方式
        method = self.config["publish_method"]
        success = False
        
        print(f"\n🎯 使用发布方式: {method}")
        
        if method == "api":
            success = self.publish_via_api(content)
        elif method == "selenium":
            success = self.publish_via_selenium(content)
        elif method == "file":
            success = self.publish_via_file(content)
        else:
            print(f"❌ 未知的发布方式: {method}")
            success = self.publish_via_file(content)  # 默认使用文件方式
        
        # 更新状态
        self.update_status(success, method)
        
        if success:
            print("\n🎉 发布流程完成！")
        else:
            print("\n⚠️  发布流程完成，但可能需要手动操作")
        
        return success
    
    def show_status(self):
        """显示发布状态"""
        print("=" * 50)
        print("小红书发布状态")
        print("=" * 50)
        
        print(f"📅 最后发布日期: {self.status.get('last_publish_date', '从未发布')}")
        print(f"📊 总发布次数: {self.status.get('publish_count', 0)}")
        print(f"✅ 成功次数: {self.status.get('success_count', 0)}")
        print(f"❌ 失败次数: {self.status.get('fail_count', 0)}")
        
        # 显示最近5次发布记录
        history = self.status.get('history', [])
        if history:
            print(f"\n📋 最近{min(5, len(history))}次发布记录:")
            for i, record in enumerate(history[-5:], 1):
                status_emoji = "✅" if record.get('success') else "❌"
                print(f"  {i}. {record.get('date')} {record.get('time')} "
                      f"[{record.get('method')}] {status_emoji}")
        
        # 显示内容文件
        content_dir = self.config["content_dir"]
        if os.path.exists(content_dir):
            files = sorted([f for f in os.listdir(content_dir) if f.endswith('.txt')])
            if files:
                print(f"\n📁 最近内容文件 ({len(files)}个):")
                for i, file in enumerate(files[-3:], 1):
                    filepath = os.path.join(content_dir, file)
                    size = os.path.getsize(filepath) if os.path.exists(filepath) else 0
                    print(f"  {i}. {file} ({size/1024:.1f}KB)")
        
        print("\n⚙️  当前配置:")
        print(f"  发布方式: {self.config['publish_method']}")
        print(f"  使用真实数据: {self.config['use_real_data']}")
        print(f"  保存内容: {self.config['save_content']}")
        print(f"  内容目录: {self.config['content_dir']}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='小红书发布器')
    parser.add_argument('--config', help='配置文件路径')
    parser.add_argument('--method', choices=['file', 'api', 'selenium'], 
                       help='发布方式（覆盖配置）')
    parser.add_argument('--content', help='直接发布的内容（不生成）')
    parser.add_argument('--status', action='store_true', help='显示状态')
    parser.add_argument('--test', action='store_true', help='测试模式（不实际发布）')
    
    args = parser.parse_args()
    
    # 创建发布器
    publisher = XiaohongshuPublisher(args.config)
    
    # 如果指定了发布方式，覆盖配置
    if args.method:
        publisher.config["publish_method"] = args.method
    
    # 显示状态
    if args.status:
        publisher.show_status()
        return
    
    # 测试模式
    if args.test:
        print("🧪 测试模式 - 只生成内容，不发布")
        content = publisher.generate_content()
        if content:
            print("\n生成的内容预览:")
            print("-" * 50)
            print(content[:300] + "..." if len(content) > 300 else content)
            print("-" * 50)
        return
    
    # 发布内容
    publisher.publish(args.content)

if __name__ == "__main__":
    main()