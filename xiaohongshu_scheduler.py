#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书定时发布任务管理器
支持定时发布、模板管理、批量发布等功能

使用方法:
    python xiaohongshu_scheduler.py add --title "测试" --content "内容" --images a.jpg,b.jpg --schedule "2026-02-13 10:00"
    python xiaohongshu_scheduler.py list
    python xiaohongshu_scheduler.py run  # 执行待发布的任务
"""

import asyncio
import json
import argparse
import os
import schedule
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict
from dataclasses import dataclass, asdict

# 导入发布器
from xiaohongshu_poster import XHSPoster


@dataclass
class PostTask:
    """发布任务"""
    id: str
    type: str  # 'image' or 'video'
    title: str
    content: str
    files: List[str]  # 图片列表或视频路径
    cover: Optional[str]  # 视频封面
    topics: List[str]
    schedule_time: Optional[str]  # 定时时间，None表示立即发布
    status: str  # 'pending', 'posted', 'failed'
    created_at: str
    posted_at: Optional[str] = None
    error_msg: Optional[str] = None


class XHSScheduler:
    """小红书发布调度器"""
    
    def __init__(self):
        self.data_dir = Path.home() / '.xiaohongshu_scheduler'
        self.data_dir.mkdir(exist_ok=True)
        self.tasks_file = self.data_dir / 'tasks.json'
        self.templates_file = self.data_dir / 'templates.json'
    
    def load_tasks(self) -> List[PostTask]:
        """加载所有任务"""
        if not self.tasks_file.exists():
            return []
        
        with open(self.tasks_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return [PostTask(**item) for item in data]
    
    def save_tasks(self, tasks: List[PostTask]):
        """保存所有任务"""
        with open(self.tasks_file, 'w', encoding='utf-8') as f:
            json.dump([asdict(t) for t in tasks], f, ensure_ascii=False, indent=2)
    
    def add_task(self, task: PostTask):
        """添加任务"""
        tasks = self.load_tasks()
        tasks.append(task)
        self.save_tasks(tasks)
        print(f"✅ 任务已添加，ID: {task.id}")
    
    def list_tasks(self, status: Optional[str] = None):
        """列出任务"""
        tasks = self.load_tasks()
        
        if status:
            tasks = [t for t in tasks if t.status == status]
        
        if not tasks:
            print("暂无任务")
            return
        
        print(f"\n{'='*80}")
        print(f"{'ID':<15} {'类型':<8} {'状态':<10} {'计划时间':<20} {'标题':<30}")
        print(f"{'-'*80}")
        
        for task in tasks:
            schedule = task.schedule_time or "立即"
            title = task.title[:28] + "..." if len(task.title) > 30 else task.title
            print(f"{task.id:<15} {task.type:<8} {task.status:<10} {schedule:<20} {title:<30}")
        
        print(f"{'='*80}")
        print(f"共 {len(tasks)} 个任务\n")
    
    def delete_task(self, task_id: str):
        """删除任务"""
        tasks = self.load_tasks()
        tasks = [t for t in tasks if t.id != task_id]
        self.save_tasks(tasks)
        print(f"✅ 任务 {task_id} 已删除")
    
    async def execute_task(self, task: PostTask, poster: XHSPoster) -> bool:
        """执行单个任务"""
        try:
            print(f"\n{'='*50}")
            print(f"正在执行任务: {task.title}")
            print(f"{'='*50}")
            
            if task.type == 'image':
                success = await poster.post_image_note(
                    title=task.title,
                    content=task.content,
                    images=task.files,
                    topics=task.topics
                )
            else:  # video
                success = await poster.post_video_note(
                    title=task.title,
                    content=task.content,
                    video_path=task.files[0],
                    cover_path=task.cover,
                    topics=task.topics
                )
            
            # 更新任务状态
            task.status = 'posted' if success else 'failed'
            task.posted_at = datetime.now().isoformat()
            
            return success
            
        except Exception as e:
            task.status = 'failed'
            task.error_msg = str(e)
            print(f"❌ 任务执行失败: {e}")
            return False
    
    async def run_pending_tasks(self, headless: bool = False):
        """运行所有待发布的任务"""
        tasks = self.load_tasks()
        pending = [t for t in tasks if t.status == 'pending']
        
        if not pending:
            print("没有待发布的任务")
            return
        
        print(f"发现 {len(pending)} 个待发布任务\n")
        
        async with XHSPoster(headless=headless) as poster:
            for task in pending:
                success = await self.execute_task(task, poster)
                
                # 保存更新后的任务状态
                for i, t in enumerate(tasks):
                    if t.id == task.id:
                        tasks[i] = task
                        break
                self.save_tasks(tasks)
                
                # 任务间隔，避免发布过快
                if not success:
                    print("等待 10 秒后重试下一个任务...")
                    await asyncio.sleep(10)
                else:
                    print("等待 5 秒后发布下一个...")
                    await asyncio.sleep(5)
    
    async def run_scheduler(self, headless: bool = False):
        """启动定时调度器"""
        print("启动小红书定时发布调度器...")
        print("按 Ctrl+C 停止\n")
        
        # 每分钟检查一次待发布任务
        async def check_and_run():
            tasks = self.load_tasks()
            now = datetime.now()
            
            for task in tasks:
                if task.status != 'pending' or not task.schedule_time:
                    continue
                
                try:
                    schedule_dt = datetime.fromisoformat(task.schedule_time)
                    # 如果在5分钟内，则发布
                    if 0 <= (schedule_dt - now).total_seconds() <= 300:
                        print(f"时间到了！执行定时任务: {task.title}")
                        async with XHSPoster(headless=headless) as poster:
                            await self.execute_task(task, poster)
                            
                        for i, t in enumerate(tasks):
                            if t.id == task.id:
                                tasks[i] = task
                                break
                        self.save_tasks(tasks)
                        
                except Exception as e:
                    print(f"检查任务时间失败: {e}")
        
        while True:
            try:
                await check_and_run()
                await asyncio.sleep(60)  # 每分钟检查一次
            except KeyboardInterrupt:
                print("\n调度器已停止")
                break


# 内容模板
CONTENT_TEMPLATES = {
    "morning_greeting": {
        "title": "早安分享",
        "content": "新的一天，新的开始☀️\n\n#早安 #生活记录",
        "topics": ["早安", "生活记录"]
    },
    "market_daily": {
        "title": "今日股市复盘",
        "content": "今日市场走势分析📈\n\n【大盘】\n【板块】\n【个股】\n\n投资有风险，入市需谨慎\n\n#股票 #投资 #理财",
        "topics": ["股票", "投资", "理财"]
    },
    "tech_share": {
        "title": "技术分享",
        "content": "今天分享一个实用技巧💡\n\n#技术分享 #编程 #干货",
        "topics": ["技术分享", "编程", "干货"]
    }
}


def generate_task_id() -> str:
    """生成任务ID"""
    return datetime.now().strftime("%Y%m%d%H%M%S") + str(int(time.time() * 1000) % 1000)


def main():
    parser = argparse.ArgumentParser(description='小红书定时发布管理器')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 添加任务
    add_parser = subparsers.add_parser('add', help='添加发布任务')
    add_parser.add_argument('--type', choices=['image', 'video'], required=True)
    add_parser.add_argument('--title', required=True)
    add_parser.add_argument('--content', required=True)
    add_parser.add_argument('--files', help='文件路径，多个用逗号分隔')
    add_parser.add_argument('--cover', help='视频封面（视频类型）')
    add_parser.add_argument('--topics', help='话题标签，多个用逗号分隔')
    add_parser.add_argument('--schedule', help='定时发布时间 (YYYY-MM-DD HH:MM)')
    add_parser.add_argument('--template', help='使用预设模板 (morning_greeting/market_daily/tech_share)')
    
    # 列出任务
    list_parser = subparsers.add_parser('list', help='列出所有任务')
    list_parser.add_argument('--status', choices=['pending', 'posted', 'failed'])
    
    # 删除任务
    del_parser = subparsers.add_parser('delete', help='删除任务')
    del_parser.add_argument('id', help='任务ID')
    
    # 立即执行
    run_parser = subparsers.add_parser('run', help='立即执行所有待发布任务')
    run_parser.add_argument('--headless', action='store_true', help='无头模式')
    
    # 启动定时调度器
    scheduler_parser = subparsers.add_parser('scheduler', help='启动定时调度器')
    scheduler_parser.add_argument('--headless', action='store_true')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    scheduler = XHSScheduler()
    
    if args.command == 'add':
        # 处理模板
        if args.template and args.template in CONTENT_TEMPLATES:
            template = CONTENT_TEMPLATES[args.template]
            title = template['title']
            content = template['content']
            topics = template['topics']
        else:
            title = args.title
            content = args.content
            topics = args.topics.split(',') if args.topics else []
        
        files = args.files.split(',') if args.files else []
        
        task = PostTask(
            id=generate_task_id(),
            type=args.type,
            title=title,
            content=content,
            files=files,
            cover=args.cover,
            topics=topics,
            schedule_time=args.schedule,
            status='pending',
            created_at=datetime.now().isoformat()
        )
        
        scheduler.add_task(task)
        
        if args.schedule:
            print(f"⏰ 将在 {args.schedule} 自动发布")
        else:
            print("💡 使用 'run' 命令或 'scheduler' 启动调度器来发布")
    
    elif args.command == 'list':
        scheduler.list_tasks(args.status)
    
    elif args.command == 'delete':
        scheduler.delete_task(args.id)
    
    elif args.command == 'run':
        asyncio.run(scheduler.run_pending_tasks(headless=args.headless))
    
    elif args.command == 'scheduler':
        asyncio.run(scheduler.run_scheduler(headless=args.headless))


if __name__ == '__main__':
    main()
