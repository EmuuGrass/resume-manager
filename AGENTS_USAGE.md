# 🎯 专业助手使用指南

你已经配置了4个专业助手，可以通过以下方式使用：

## 📋 助手列表

1. **技术开发助手** (`coder`)
   - 模型：DeepSeek Coder
   - 擅长：写代码、调试、优化、技术实现
   - 系统提示：专业的软件开发助手

2. **投资分析助手** (`investor`)
   - 模型：Qwen3 Max (阿里云US)
   - 擅长：股票分析、基金研究、市场趋势、风险评估
   - 系统提示：专业的投资分析师

3. **学习研究助手** (`learner`)
   - 模型：DeepSeek Chat
   - 擅长：搜索信息、整理资料、分析新技术
   - 系统提示：学习研究助手

4. **生活管理助手** (`life`)
   - 模型：Qwen Flash Character (阿里云)
   - 擅长：日程安排、提醒事项、日常事务
   - 系统提示：生活管理助手

## 🚀 使用方法

### 方法1：使用脚本（推荐）
```bash
cd /home/admin/clawd
./agent-manager.sh
```

### 方法2：直接命令
```bash
# 技术开发任务
moltbot sessions spawn --agent-id coder --task "帮我写一个Python爬虫"

# 投资分析任务
moltbot sessions spawn --agent-id investor --task "分析一下茅台股票"

# 学习研究任务  
moltbot sessions spawn --agent-id learner --task "帮我研究一下Rust语言"

# 生活管理任务
moltbot sessions spawn --agent-id life --task "提醒我明天下午3点开会"
```

### 方法3：在Moltbot会话中
在Moltbot聊天中，你可以：
1. 直接说"启动技术助手帮我写代码"
2. 或者说"让投资助手分析一下股票"

## 💡 使用场景示例

### 技术开发场景
```bash
# 写代码
moltbot sessions spawn --agent-id coder --task "写一个Flask REST API"

# 调试问题
moltbot sessions spawn --agent-id coder --task "帮我调试这个Python错误"

# 优化代码
moltbot sessions spawn --agent-id coder --task "优化这个SQL查询性能"
```

### 投资分析场景
```bash
# 股票分析
moltbot sessions spawn --agent-id investor --task "分析腾讯控股的投资价值"

# 基金研究
moltbot sessions spawn --agent-id investor --task "推荐几只科技主题基金"

# 市场趋势
moltbot sessions spawn --agent-id investor --task "分析当前A股市场趋势"
```

### 学习研究场景
```bash
# 技术学习
moltbot sessions spawn --agent-id learner --task "帮我学习Docker容器技术"

# 资料整理
moltbot sessions spawn --agent-id learner --task "整理React Hooks的最佳实践"

# 信息搜索
moltbot sessions spawn --agent-id learner --task "搜索最新的AI技术进展"
```

### 生活管理场景
```bash
# 日程安排
moltbot sessions spawn --agent-id life --task "帮我安排下周的工作日程"

# 提醒设置
moltbot sessions spawn --agent-id life --task "设置每周五下午健身提醒"

# 事务管理
moltbot sessions spawn --agent-id life --task "整理我的待办事项清单"
```

## 🔧 高级用法

### 并行处理
你可以同时启动多个助手处理不同任务：
```bash
# 同时进行
moltbot sessions spawn --agent-id coder --task "写代码" &
moltbot sessions spawn --agent-id investor --task "分析股票" &
```

### 结果通知
子agent完成任务后会通知你，你可以在Moltbot主会话中查看结果。

### 会话管理
使用以下命令管理会话：
```bash
# 查看所有会话
moltbot sessions list

# 查看特定会话历史
moltbot sessions history --session-key <session-key>
```

## 🎨 个性化定制

你可以修改每个助手的系统提示词，在`/home/admin/clawd/`目录下找到对应的配置文件。

---

**提示**：每个助手都有专门的技能和知识领域，选择合适的助手能让任务完成得更高效！