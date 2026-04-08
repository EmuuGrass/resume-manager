# 📱 飞书集成配置指南

将每日行业报告自动发送到你的飞书

## 🎯 功能特点
- ✅ 每日收盘后自动发送报告到飞书
- ✅ 支持完整报告和精简版报告
- ✅ 美观的飞书卡片格式
- ✅ 支持测试连接和调试

## 📋 配置步骤

### 步骤1：创建飞书机器人

1. **打开飞书**，创建一个新群聊（或使用现有群聊）
2. 点击群聊右上角 **···** → **设置**
3. 选择 **群机器人** → **添加机器人**
4. 选择 **自定义机器人**
5. 设置机器人信息：
   - 机器人名称：`投资助手`
   - 描述：`每日行业报告推送`
   - 其他选项保持默认
6. 点击 **添加**，复制 **Webhook地址**

### 步骤2：配置本地环境

创建配置文件：
```bash
cat > /home/admin/clawd/.feishu_config << 'EOF'
# 飞书机器人Webhook地址
FEISHU_WEBHOOK_URL='https://open.feishu.cn/open-apis/bot/v2/hook/xxxxxxxx'
EOF
```

或者设置环境变量：
```bash
export FEISHU_WEBHOOK_URL='https://open.feishu.cn/open-apis/bot/v2/hook/xxxxxxxx'
```

### 步骤3：测试连接

```bash
cd /home/admin/clawd/skills/daily-industry-report

# 测试飞书连接
python3 feishu_integration.py test

# 或指定Webhook地址测试
python3 feishu_integration.py test '你的webhook地址'
```

### 步骤4：手动发送测试报告

```bash
cd /home/admin/clawd/skills/daily-industry-report
./send_to_feishu.sh
```

## 🚀 自动发送设置

### 方法1：使用crontab（推荐）

```bash
# 编辑crontab
crontab -e

# 添加以下行（工作日16:05发送）
5 16 * * 1-5 cd /home/admin/clawd/skills/daily-industry-report && ./send_to_feishu.sh

# 保存并退出
```

### 方法2：使用Moltbot定时任务

```bash
# 创建Moltbot定时任务
moltbot cron add --name "飞书报告推送" \
  --schedule "0 16 * * 1-5" \
  --timezone "Asia/Shanghai" \
  --payload '{"kind":"systemEvent","text":"飞书报告推送中..."}' \
  --session-target main
```

## 📊 报告内容

### 精简版报告（默认）
- 板块表现对比
- 投资建议
- 明日展望
- 报告时间

### 完整版报告
- 所有详细分析
- 资金流向
- 技术趋势
- 风险提示

## 🔧 自定义配置

### 修改发送时间
编辑crontab：
```bash
# 不同时间示例
30 9 * * 1-5    # 开盘前9:30
0 12 * * 1-5    # 午间12:00  
5 16 * * 1-5    # 收盘后16:05（推荐）
0 20 * * 1-5    # 晚间20:00
```

### 修改报告格式
编辑 `feishu_integration.py` 中的 `send_daily_report` 方法

### 添加更多接收人
在飞书机器人设置中添加更多群聊或人员

## 🐛 故障排除

### 问题1：收不到消息
- 检查Webhook地址是否正确
- 检查飞书机器人是否被禁用
- 检查网络连接

### 问题2：消息格式错误
- 检查报告内容是否包含特殊字符
- 检查飞书卡片格式是否支持

### 问题3：定时任务不执行
- 检查crontab语法
- 检查脚本执行权限
- 查看系统日志：`grep CRON /var/log/syslog`

### 问题4：Python依赖问题
```bash
# 安装依赖
pip3 install requests

# 检查Python版本
python3 --version
```

## 📱 飞书效果预览

### 消息卡片样式：
```
📈 2026年02月09日 6大核心赛道日报
────────────────────────────
🚀 今日板块表现对比:
🔥 电网 +2.50% 领涨: 中国西电 (+4.20%)
🔥 光伏 +4.80% 领涨: 阳光电源 (+6.50%)
...

🎯 投资建议:
1. 重点关注光伏板块
2. 适度参与半导体板块
...

🔮 明日展望:
1. 继续关注科技成长主线
2. 观察资金是否持续流入
...

📅 报告时间: 2026-02-09 16:05
```

## 💡 使用建议

### 最佳实践：
1. **创建专用群聊**：`投资报告推送群`
2. **设置免打扰时段**：避免非交易时间打扰
3. **定期检查配置**：每月检查一次Webhook状态
4. **备份配置文件**：防止配置丢失

### 扩展功能：
1. **添加紧急提醒**：板块异动时立即通知
2. **个性化推送**：根据持仓推送相关报告
3. **历史报告查询**：通过飞书命令查询历史报告

## 📞 支持与反馈

如有问题，请检查：
1. 飞书机器人文档：https://open.feishu.cn/document/client-docs/bot-v3/add-custom-bot
2. 脚本日志：`/home/admin/clawd/reports/feishu_send.log`
3. 联系开发者：通过Moltbot会话

---

**配置完成后，你将在每个交易日收盘后自动收到飞书报告！** 🎉