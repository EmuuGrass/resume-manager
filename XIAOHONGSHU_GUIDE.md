# 小红书自动发布系统使用指南

## 📋 目录
1. [功能介绍](#功能介绍)
2. [安装依赖](#安装依赖)
3. [快速开始](#快速开始)
4. [命令行使用](#命令行使用)
5. [定时任务](#定时任务)
6. [注意事项](#注意事项)

---

## 功能介绍

本系统包含两个核心脚本：

### 1. `xiaohongshu_poster.py` - 基础发布脚本
- 支持图文笔记发布（最多9张图片）
- 支持视频笔记发布
- 支持添加话题标签
- 支持扫码登录

### 2. `xiaohongshu_scheduler.py` - 定时任务管理器
- 添加/删除/查看发布任务
- 支持定时发布
- 支持批量发布
- 支持内容模板
- 支持任务状态跟踪

---

## 安装依赖

```bash
# 安装 Python 依赖
pip install playwright schedule

# 安装浏览器
playwright install chromium
```

---

## 快速开始

### 第一步：登录小红书

首次使用需要登录：

```bash
# 运行基础脚本进行登录
python xiaohongshu_poster.py --type image --title "测试" --content "测试内容" --images test.jpg
```

系统会打开浏览器，你需要：
1. 使用小红书APP扫描页面二维码
2. 登录成功后，系统会保存登录状态

### 第二步：发布第一条笔记

**图文笔记：**
```bash
python xiaohongshu_poster.py \
  --type image \
  --title "今天的穿搭分享" \
  --content "今天分享一套日常穿搭\n#穿搭 #日常" \
  --images /path/to/image1.jpg,/path/to/image2.jpg \
  --topics "穿搭,日常"
```

**视频笔记：**
```bash
python xiaohongshu_poster.py \
  --type video \
  --title "美食制作教程" \
  --content "今天教大家做一道家常菜\n#美食 #教程" \
  --video /path/to/video.mp4 \
  --cover /path/to/cover.jpg \
  --topics "美食,教程"
```

---

## 命令行使用

### 基础发布脚本

```bash
python xiaohongshu_poster.py \
  --type {image|video} \
  --title "标题" \
  --content "内容" \
  --images "图片1.jpg,图片2.jpg" \  # 图文类型
  --video "视频.mp4" \              # 视频类型
  [--cover "封面.jpg"] \           # 视频封面（可选）
  [--topics "话题1,话题2"] \       # 话题标签（可选）
  [--headless]                      # 无头模式（可选）
```

### 定时任务管理器

#### 1. 添加任务

**立即发布：**
```bash
python xiaohongshu_scheduler.py add \
  --type image \
  --title "测试标题" \
  --content "测试内容" \
  --files /path/to/image.jpg
```

**定时发布：**
```bash
python xiaohongshu_scheduler.py add \
  --type image \
  --title "早安问候" \
  --content "新的一天开始了！" \
  --files /path/to/morning.jpg \
  --schedule "2026-02-13 08:00"
```

**使用模板：**
```bash
python xiaohongshu_scheduler.py add \
  --type image \
  --files /path/to/image.jpg \
  --template morning_greeting
```

可用模板：
- `morning_greeting` - 早安分享
- `market_daily` - 股市复盘
- `tech_share` - 技术分享

#### 2. 查看任务列表

```bash
# 查看所有任务
python xiaohongshu_scheduler.py list

# 查看待发布任务
python xiaohongshu_scheduler.py list --status pending

# 查看已发布任务
python xiaohongshu_scheduler.py list --status posted
```

#### 3. 删除任务

```bash
python xiaohongshu_scheduler.py delete <任务ID>
```

#### 4. 立即执行待发布任务

```bash
# 普通模式
python xiaohongshu_scheduler.py run

# 无头模式
python xiaohongshu_scheduler.py run --headless
```

#### 5. 启动定时调度器

```bash
# 普通模式（可以看到浏览器操作）
python xiaohongshu_scheduler.py scheduler

# 无头模式（后台运行）
python xiaohongshu_scheduler.py scheduler --headless
```

---

## 定时任务

### 使用 Crontab

添加定时任务，每天早上8点自动发布早安问候：

```bash
# 编辑 crontab
crontab -e

# 添加以下行（每天早上8点执行）
0 8 * * * cd /home/admin/clawd && python xiaohongshu_scheduler.py run --headless >> logs/xhs_cron.log 2>&1

# 或者启动调度器（持续运行）
@reboot cd /home/admin/clawd && nohup python xiaohongshu_scheduler.py scheduler --headless >> logs/xhs_scheduler.log 2>&1 &
```

### 使用 Moltbot Cron

```bash
# 添加定时任务（每天早上8点）
moltbot cron add \
  --name "小红书早安发布" \
  --schedule "0 8 * * *" \
  --command "cd /home/admin/clawd && python xiaohongshu_scheduler.py run --headless"
```

### 示例场景

#### 场景1：每日股市复盘

```bash
# 创建一个脚本获取股市数据并发布
python xiaohongshu_scheduler.py add \
  --type image \
  --title "今日股市复盘" \
  --content "（内容将通过脚本自动获取）" \
  --template market_daily \
  --files /path/to/chart.png \
  --schedule "2026-02-12 15:30"
```

#### 场景2：批量发布

```python
# batch_post.py - 批量创建发布任务
import os

posts = [
    {"title": "周一穿搭", "content": "周一的穿搭分享", "image": "monday.jpg"},
    {"title": "周二穿搭", "content": "周二的穿搭分享", "image": "tuesday.jpg"},
    # ...
]

for i, post in enumerate(posts):
    schedule = f"2026-02-{13+i} 10:00"
    os.system(f"""
        python xiaohongshu_scheduler.py add \
            --type image \
            --title "{post['title']}" \
            --content "{post['content']}" \
            --files {post['image']} \
            --schedule "{schedule}"
    """)
```

---

## 注意事项

### ⚠️ 重要提示

1. **登录状态**
   - 首次使用必须扫码登录
   - 登录状态会保存，但可能会过期
   - 如果遇到登录问题，删除 `~/.xhs_state.json` 重新登录

2. **发布频率**
   - 小红书有反爬虫机制
   - 建议每次发布间隔至少5秒
   - 每天发布数量不要过多（建议5-10条以内）

3. **内容规范**
   - 确保内容符合小红书社区规范
   - 避免发布违规内容
   - 图片大小建议不超过10MB
   - 视频建议横屏 16:9 或竖屏 9:16

4. **无头模式**
   - 开发测试时建议不使用 `--headless`，方便观察
   - 正式运行时可以添加 `--headless` 在后台运行

### 🔧 故障排除

**问题1：无法打开浏览器**
```bash
# 安装 Playwright 浏览器
playwright install chromium

# 或者安装所有浏览器
playwright install
```

**问题2：登录失败**
```bash
# 清除登录状态重新登录
rm ~/.xhs_state.json
rm ~/.xiaohongshu_config.json

# 重新运行脚本登录
python xiaohongshu_poster.py ...
```

**问题3：发布按钮不可用**
- 检查标题和内容是否填写完整
- 检查图片/视频是否上传成功
- 可能是小红书页面结构变化，需要更新脚本

**问题4：被检测为机器人**
- 增加 `--slow-mo` 延迟
- 减少发布频率
- 使用正常的浏览器使用一段时间后再尝试

### 📁 文件说明

```
~/.xiaohongshu_config.json      # 配置文件（账号信息）
~/.xhs_state.json               # 登录状态文件
~/.xiaohongshu_scheduler/       # 定时任务数据目录
├── tasks.json                  # 任务列表
└── templates.json              # 自定义模板
```

---

## 🚀 进阶功能

### 1. 自动获取股市数据发布

结合之前的股票脚本，可以自动获取数据并发布：

```python
# stock_xhs_poster.py
from get_real_sectors import get_sectors_data
import os

# 获取板块数据
data = get_sectors_data()

# 生成图片（使用 matplotlib 或其他工具）
# ...

# 发布到小红书
os.system(f"""
python xiaohongshu_poster.py \
  --type image \
  --title "今日股市板块排行" \
  --content "{data['summary']}" \
  --images /path/to/chart.png
""")
```

### 2. 多账号管理

可以通过复制脚本，使用不同的配置文件路径来实现多账号：

```python
# 修改脚本中的配置文件路径
self.config_file = Path.home() / f".xiaohongshu_config_{account_id}.json"
```

### 3. 与飞书机器人联动

发布成功后通知飞书：

```python
# 在发布成功后调用飞书通知
import requests

webhook = "https://open.feishu.cn/..."
requests.post(webhook, json={
    "msg_type": "text",
    "content": {"text": f"小红书笔记已发布：{title}"}
})
```

---

## 📞 技术支持

如有问题，可以：
1. 检查脚本输出的错误信息
2. 查看小红书创作者平台是否有变化
3. 更新 Playwright 和浏览器

祝你使用愉快！🎉
