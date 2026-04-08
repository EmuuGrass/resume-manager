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
