#!/bin/bash
# 完整的飞书集成安装脚本

echo "🚀 飞书集成完整安装向导"
echo "================================"
echo ""

# 检查环境
echo "🔍 检查系统环境..."
if ! command -v python3 &> /dev/null; then
    echo "❌ 需要 Python3，请先安装"
    exit 1
fi

if ! python3 -c "import requests" &> /dev/null; then
    echo "📦 安装 requests 库..."
    pip3 install requests
fi

# 创建必要的目录
echo "📁 创建目录..."
REPORT_DIR="/home/admin/clawd/reports"
mkdir -p "$REPORT_DIR"

# 复制文件到系统目录
echo "📄 复制飞书集成文件..."
SKILL_DIR="/opt/moltbot/skills/daily-industry-report"
if [ ! -d "$SKILL_DIR" ]; then
    echo "❌ 技能目录不存在，请先安装每日行业报告技能"
    exit 1
fi

sudo cp feishu_integration.py "$SKILL_DIR/"
sudo cp send_to_feishu.sh "$SKILL_DIR/"
sudo chmod +x "$SKILL_DIR/send_to_feishu.sh"

# 检查飞书配置
CONFIG_FILE="/home/admin/clawd/.feishu_config"
echo ""
echo "📋 飞书配置检查..."

if [ -f "$CONFIG_FILE" ]; then
    echo "✅ 配置文件已存在: $CONFIG_FILE"
    source "$CONFIG_FILE"
    if [ -n "$FEISHU_WEBHOOK_URL" ]; then
        echo "✅ Webhook地址已配置"
    else
        echo "❌ Webhook地址为空"
    fi
else
    echo "❌ 配置文件不存在"
fi

echo ""
echo "📱 飞书机器人创建指南:"
echo "========================"
echo "1. 打开飞书，创建群聊（或使用现有群聊）"
echo "2. 点击群聊右上角 ··· → 设置"
echo "3. 选择 群机器人 → 添加机器人"
echo "4. 选择 自定义机器人"
echo "5. 设置机器人信息："
echo "   - 名称：投资助手"
echo "   - 描述：每日行业报告推送"
echo "6. 点击 添加，复制 Webhook地址"
echo ""
echo "📝 创建配置文件:"
echo "cat > $CONFIG_FILE << 'EOF'"
echo "# 飞书机器人Webhook地址"
echo "FEISHU_WEBHOOK_URL='https://open.feishu.cn/open-apis/bot/v2/hook/xxxxxxxx'"
echo "EOF"
echo ""
echo "🔧 或直接设置环境变量:"
echo "export FEISHU_WEBHOOK_URL='你的webhook地址'"

echo ""
echo "🧪 测试连接:"
echo "============"
echo "配置完成后，运行以下命令测试:"
echo "cd /home/admin/clawd/skills/daily-industry-report"
echo "python3 feishu_integration.py test"

echo ""
echo "🚀 手动发送测试报告:"
echo "==================="
echo "./send_to_feishu.sh"

echo ""
echo "⏰ 设置定时自动发送（推荐）:"
echo "==========================="
echo "编辑crontab:"
echo "crontab -e"
echo ""
echo "添加以下行（工作日16:05发送）:"
echo "# 每日行业报告飞书推送"
echo "5 16 * * 1-5 cd /home/admin/clawd/skills/daily-industry-report && ./send_to_feishu.sh"
echo ""
echo "其他时间示例:"
echo "30 9 * * 1-5    # 开盘前9:30"
echo "0 12 * * 1-5    # 午间12:00"
echo "0 20 * * 1-5    # 晚间20:00"

echo ""
echo "📊 报告保存位置:"
echo "================"
echo "原始报告: $REPORT_DIR/"
echo "发送日志: $REPORT_DIR/feishu_send.log"

echo ""
echo "✅ 安装完成！"
echo ""
echo "🎯 下一步操作:"
echo "1. 按照指南创建飞书机器人"
echo "2. 配置Webhook地址"
echo "3. 测试连接"
echo "4. 设置定时任务"
echo ""
echo "💡 提示: 配置完成后，每个交易日收盘后会自动收到飞书报告！"