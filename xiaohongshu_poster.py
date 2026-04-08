#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书自动发布脚本 (Selenium 版本)
兼容 Python 3.6+

使用方法:
    python xiaohongshu_poster_selenium.py --type image --title "测试" --content "测试内容" --images path/to/image1.jpg
"""

import time
import json
import argparse
import os
from datetime import datetime
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class XHSPoster:
    """小红书自动发布器 (Selenium版)"""
    
    LOGIN_URL = "https://creator.xiaohongshu.com/login"
    PUBLISH_URL = "https://creator.xiaohongshu.com/publish/publish"
    
    def __init__(self, headless: bool = False):
        self.headless = headless
        self.driver = None
        self.config_file = Path.home() / ".xiaohongshu_config.json"
    
    def __enter__(self):
        """初始化浏览器"""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument('--headless')
        
        # 基础配置
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        # 隐藏自动化特征
        chrome_options.add_experimental_option('excludeSwitches', ['enable-automation'])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.wait = WebDriverWait(self.driver, 30)
        except Exception as e:
            print(f"浏览器启动失败: {e}")
            print("请确保已安装 Chrome 浏览器和 ChromeDriver")
            raise
        
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """关闭浏览器"""
        if self.driver:
            self.driver.quit()
    
    def check_login_status(self) -> bool:
        """检查登录状态"""
        try:
            self.driver.get(self.PUBLISH_URL)
            time.sleep(3)
            
            # 检查是否被重定向到登录页
            if '/login' in self.driver.current_url:
                return False
            
            # 检查是否有发布相关元素
            try:
                self.driver.find_element(By.XPATH, "//*[contains(text(), '发布笔记') or contains(text(), '上传图文')]")
                return True
            except NoSuchElementException:
                return False
                
        except Exception as e:
            print(f"检查登录状态失败: {e}")
            return False
    
    def login(self) -> bool:
        """扫码登录"""
        try:
            print("正在打开登录页面...")
            self.driver.get(self.LOGIN_URL)
            time.sleep(3)
            
            print("\n" + "="*50)
            print("请使用小红书APP扫描页面上的二维码登录")
            print("登录成功后会自动继续...")
            print("="*50 + "\n")
            
            # 等待登录完成
            max_wait = 120
            waited = 0
            while waited < max_wait:
                time.sleep(2)
                waited += 2
                
                # 检查URL变化
                current_url = self.driver.current_url
                if '/creator/home' in current_url or '/publish/publish' in current_url:
                    print(f"登录成功！({waited}秒)")
                    # 保存cookies
                    self._save_cookies()
                    return True
                
                # 检查二维码是否过期
                try:
                    qr_expired = self.driver.find_element(By.XPATH, "//*[contains(text(), '二维码已过期')]")
                    if qr_expired:
                        print("二维码已过期，请刷新页面重新扫码")
                        return False
                except:
                    pass
            
            print("登录超时")
            return False
            
        except Exception as e:
            print(f"登录失败: {e}")
            return False
    
    def _save_cookies(self):
        """保存登录cookies"""
        cookies = self.driver.get_cookies()
        cookie_file = Path.home() / '.xhs_cookies.json'
        with open(cookie_file, 'w', encoding='utf-8') as f:
            json.dump(cookies, f)
        print("登录状态已保存")
    
    def _load_cookies(self) -> bool:
        """加载登录cookies"""
        cookie_file = Path.home() / '.xhs_cookies.json'
        if not cookie_file.exists():
            return False
        
        try:
            self.driver.get(self.LOGIN_URL)
            time.sleep(2)
            
            with open(cookie_file, 'r', encoding='utf-8') as f:
                cookies = json.load(f)
            
            for cookie in cookies:
                try:
                    self.driver.add_cookie(cookie)
                except:
                    pass
            
            return True
        except Exception as e:
            print(f"加载cookies失败: {e}")
            return False
    
    def post_image_note(self, title: str, content: str, images: list, topics: list = None):
        """发布图文笔记"""
        try:
            print(f"正在发布图文笔记: {title}")
            
            # 检查登录状态
            if not self.check_login_status():
                # 尝试加载cookies
                if not self._load_cookies() or not self.check_login_status():
                    if not self.login():
                        return False
            
            # 进入发布页面
            self.driver.get(self.PUBLISH_URL)
            time.sleep(3)
            
            # 选择图文笔记
            try:
                img_tab = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//*[contains(text(), '上传图文')]"))
                )
                img_tab.click()
                time.sleep(1)
            except:
                pass  # 可能已经在图文标签页
            
            # 上传图片
            print("正在上传图片...")
            images = images[:9]  # 最多9张
            
            file_input = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']"))
            )
            
            # 构建文件路径字符串
            image_paths = ','.join([os.path.abspath(img) for img in images])
            file_input.send_keys(image_paths)
            time.sleep(5)  # 等待上传
            
            # 填写标题
            print("填写标题...")
            title_input = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@placeholder='填写标题会有更多赞哦~']"))
            )
            title_input.send_keys(title)
            time.sleep(0.5)
            
            # 填写内容
            print("填写内容...")
            content_editor = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[contenteditable='true']"))
            )
            content_editor.click()
            time.sleep(0.5)
            content_editor.send_keys(content)
            time.sleep(0.5)
            
            # 添加话题
            if topics:
                print("添加话题...")
                for topic in topics:
                    try:
                        # 查找话题输入框或直接在内容中添加
                        topic_text = f" #{topic}"
                        content_editor.send_keys(topic_text)
                        time.sleep(0.5)
                    except:
                        pass
            
            time.sleep(2)
            
            # 发布
            print("准备发布...")
            try:
                publish_btn = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), '发布笔记')]"))
                )
                
                # 检查按钮是否可用
                if publish_btn.get_attribute('disabled'):
                    print("发布按钮不可用，请检查内容是否完整")
                    return False
                
                publish_btn.click()
                time.sleep(5)
                
                # 检查是否发布成功
                try:
                    success = self.driver.find_element(By.XPATH, "//*[contains(text(), '发布成功')]")
                    if success:
                        print(f"✅ 笔记发布成功！标题: {title}")
                        return True
                except:
                    pass
                
                # 检查是否有错误提示
                try:
                    error = self.driver.find_element(By.CSS_SELECTOR, ".error-message, .errMsg")
                    error_text = error.text
                    print(f"❌ 发布失败: {error_text}")
                    return False
                except:
                    pass
                
                print("⚠️ 发布状态未知，请手动检查")
                return False
                
            except Exception as e:
                print(f"点击发布按钮失败: {e}")
                return False
                
        except Exception as e:
            print(f"发布图文笔记失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def post_video_note(self, title: str, content: str, video_path: str, 
                        cover_path: str = None, topics: list = None):
        """发布视频笔记"""
        try:
            print(f"正在发布视频笔记: {title}")
            
            # 检查登录状态
            if not self.check_login_status():
                if not self._load_cookies() or not self.check_login_status():
                    if not self.login():
                        return False
            
            # 进入发布页面
            self.driver.get(self.PUBLISH_URL)
            time.sleep(3)
            
            # 选择视频笔记
            try:
                video_tab = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//*[contains(text(), '上传视频')]"))
                )
                video_tab.click()
                time.sleep(1)
            except:
                pass
            
            # 上传视频
            print("正在上传视频...")
            file_input = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']"))
            )
            file_input.send_keys(os.path.abspath(video_path))
            print("视频上传中，请耐心等待...")
            time.sleep(10)  # 视频上传时间较长
            
            # 上传封面
            if cover_path and os.path.exists(cover_path):
                print("上传封面...")
                try:
                    cover_btn = self.driver.find_element(By.XPATH, "//*[contains(text(), '上传封面')]")
                    cover_btn.click()
                    time.sleep(1)
                    
                    cover_input = self.driver.find_element(By.CSS_SELECTOR, "input[type='file']")
                    cover_input.send_keys(os.path.abspath(cover_path))
                    time.sleep(3)
                except:
                    pass
            
            # 填写标题和内容
            print("填写标题...")
            title_input = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@placeholder='填写标题会有更多赞哦~']"))
            )
            title_input.send_keys(title)
            
            print("填写内容...")
            content_editor = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[contenteditable='true']"))
            )
            content_editor.click()
            time.sleep(0.5)
            content_editor.send_keys(content)
            
            # 添加话题
            if topics:
                for topic in topics:
                    try:
                        topic_text = f" #{topic}"
                        content_editor.send_keys(topic_text)
                        time.sleep(0.5)
                    except:
                        pass
            
            time.sleep(2)
            
            # 发布
            print("准备发布...")
            publish_btn = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), '发布笔记')]"))
            )
            publish_btn.click()
            time.sleep(5)
            
            print(f"✅ 视频笔记发布完成！标题: {title}")
            return True
            
        except Exception as e:
            print(f"发布视频笔记失败: {e}")
            import traceback
            traceback.print_exc()
            return False


def main():
    parser = argparse.ArgumentParser(description='小红书自动发布脚本 (Selenium版)')
    parser.add_argument('--type', choices=['image', 'video'], required=True)
    parser.add_argument('--title', required=True)
    parser.add_argument('--content', required=True)
    parser.add_argument('--images', help='图片路径，多个用逗号分隔（图文类型）')
    parser.add_argument('--video', help='视频路径（视频类型）')
    parser.add_argument('--cover', help='视频封面路径（可选）')
    parser.add_argument('--topics', help='话题标签，多个用逗号分隔（可选）')
    parser.add_argument('--headless', action='store_true', help='无头模式')
    
    args = parser.parse_args()
    
    # 检查参数
    if args.type == 'image' and not args.images:
        print("错误: 图文笔记需要指定 --images 参数")
        return
    
    if args.type == 'video' and not args.video:
        print("错误: 视频笔记需要指定 --video 参数")
        return
    
    # 检查文件是否存在
    if args.images:
        images = args.images.split(',')
        for img in images:
            if not os.path.exists(img):
                print(f"错误: 图片不存在: {img}")
                return
    
    if args.video and not os.path.exists(args.video):
        print(f"错误: 视频不存在: {args.video}")
        return
    
    # 开始发布
    try:
        with XHSPoster(headless=args.headless) as poster:
            topics = args.topics.split(',') if args.topics else []
            
            if args.type == 'image':
                images = args.images.split(',')
                success = poster.post_image_note(
                    title=args.title,
                    content=args.content,
                    images=images,
                    topics=topics
                )
            else:
                success = poster.post_video_note(
                    title=args.title,
                    content=args.content,
                    video_path=args.video,
                    cover_path=args.cover,
                    topics=topics
                )
            
            if success:
                print("\n✅ 发布完成！")
            else:
                print("\n❌ 发布失败")
                exit(1)
                
    except Exception as e:
        print(f"执行失败: {e}")
        import traceback
        traceback.print_exc()
        exit(1)


if __name__ == '__main__':
    main()
