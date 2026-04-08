#!/bin/bash
# 设置每日行业报告定时任务

echo "⏰ 设置每日行业报告定时任务..."
echo "================================"

# 创建报告目录
REPORT_DIR="/home/admin/clawd/reports"
mkdir -p "$REPORT_DIR"

# 创建每日报告脚本
cat > "$REPORT_DIR/generate_daily_report.sh" << 'EOF'
#!/bin/bash
# 每日行业报告生成脚本

REPORT_DIR="/home/admin/clawd/reports"
LOG_FILE="$REPORT_DIR/report.log"
DATE=$(date "+%Y-%m-%d")

echo "[$(date '+%Y-%m-%d %H:%M:%S')] 开始生成每日行业报告..." >> "$LOG_FILE"

# 生成报告
cd /home/admin/clawd/skills/daily-industry-report
python3 daily_report.py 详细 > "$REPORT_DIR/daily_$DATE.txt"

if [ $? -eq 0 ]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 报告生成成功: $REPORT_DIR/daily_$DATE.txt" >> "$LOG_FILE"
    
    # 发送到Moltbot（可选）
    # echo "/行业报告" | moltbot --session main
    
    # 发送通知（可选）
    # echo "📈 今日行业报告已生成！" > /tmp/notification.txt
else
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 报告生成失败" >> "$LOG_FILE"
fi

# 清理旧报告（保留最近30天）
find "$REPORT_DIR" -name "daily_*.txt" -mtime +30 -delete
EOF

chmod +x "$REPORT_DIR/generate_daily_report.sh"

# 创建Moltbot定时任务配置
cat > "$REPORT_DIR/moltbot_cron.json" << 'EOF'
{
  "name": "每日行业报告",
  "schedule": {
    "kind": "cron",
    "expr": "0 16 * * 1-5",
    "tz": "Asia/Shanghai"
  },
  "payload": {
    "kind": "systemEvent",
    "text": "📈 收盘了！需要查看今日5大核心赛道（电网/光伏/半导体/AI/新能源汽车）表现吗？输入 /行业报告"
  },
  "sessionTarget": "main",
  "enabled": true
}
EOF

echo "✅ 定时任务配置完成！"
echo ""
echo "📋 配置详情:"
echo "   报告目录: $REPORT_DIR"
echo "   生成脚本: $REPORT_DIR/generate_daily_report.sh"
echo "   定时任务: 工作日16:00（收盘后）"
echo ""
echo "🚀 手动测试:"
echo "   cd /home/admin/clawd/skills/daily-industry-report"
echo "   python3 daily_report.py"
echo ""
echo "⏰ 设置Moltbot定时任务:"
echo "   将 $REPORT_DIR/moltbot_cron.json 内容添加到Moltbot配置"
echo ""
echo "💡 建议:"
echo "   1. 每日收盘后查看报告"
echo "   2. 根据报告调整投资策略"
echo "   3. 长期跟踪板块趋势"