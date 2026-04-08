#!/bin/bash
# 发送每日行业报告到飞书

echo "📤 发送每日行业报告到飞书..."
echo "================================"

# 配置文件
CONFIG_FILE="/home/admin/clawd/.feishu_config"
REPORT_DIR="/home/admin/clawd/reports"

# 检查飞书配置
if [ ! -f "$CONFIG_FILE" ]; then
    echo "❌ 飞书配置未设置"
    echo ""
    echo "📋 请先配置飞书Webhook:"
    echo "1. 在飞书中创建群聊"
    echo "2. 添加'群机器人' -> '自定义机器人'"
    echo "3. 设置机器人名称（如：投资助手）"
    echo "4. 复制Webhook地址"
    echo ""
    echo "📝 创建配置文件:"
    echo "cat > $CONFIG_FILE << 'EOF'"
    echo "FEISHU_WEBHOOK_URL='https://open.feishu.cn/open-apis/bot/v2/hook/xxxxxxxx'"
    echo "EOF"
    echo ""
    echo "🔧 或设置环境变量:"
    echo "export FEISHU_WEBHOOK_URL='你的webhook地址'"
    exit 1
fi

# 加载配置
source "$CONFIG_FILE"

if [ -z "$FEISHU_WEBHOOK_URL" ]; then
    echo "❌ 飞书Webhook地址未配置"
    echo "请在 $CONFIG_FILE 中设置 FEISHU_WEBHOOK_URL"
    exit 1
fi

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 需要 Python3"
    exit 1
fi

# 生成今日报告
echo "📊 生成今日行业报告..."
DATE=$(date "+%Y-%m-%d")
REPORT_FILE="$REPORT_DIR/daily_$DATE.txt"

cd /home/admin/clawd/skills/daily-industry-report
python3 daily_report.py > "$REPORT_FILE"

if [ $? -ne 0 ]; then
    echo "❌ 报告生成失败"
    exit 1
fi

echo "✅ 报告已生成: $REPORT_FILE"

# 发送到飞书
echo "📤 发送报告到飞书..."
python3 -c "
import sys
sys.path.append('.')
from feishu_integration import FeishuNotifier

# 读取报告内容
with open('$REPORT_FILE', 'r', encoding='utf-8') as f:
    report_content = f.read()

# 发送报告
notifier = FeishuNotifier('$FEISHU_WEBHOOK_URL')
if notifier.send_daily_report(report_content):
    print('✅ 报告已发送到飞书')
else:
    print('❌ 发送到飞书失败')
    sys.exit(1)
"

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 完成！"
    echo "📱 请检查飞书是否收到报告"
    echo ""
    echo "📋 报告内容包含:"
    echo "   • 6大板块表现对比"
    echo "   • 投资建议"
    echo "   • 明日展望"
    echo "   • 风险提示"
else
    echo "❌ 发送失败"
    exit 1
fi

# 记录日志
LOG_FILE="$REPORT_DIR/feishu_send.log"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] 报告发送到飞书: $REPORT_FILE" >> "$LOG_FILE"

echo ""
echo "⏰ 设置定时自动发送:"
echo "   crontab -e"
echo "   # 添加以下行（工作日16:05发送）"
echo "   5 16 * * 1-5 cd /home/admin/clawd/skills/daily-industry-report && ./send_to_feishu.sh"