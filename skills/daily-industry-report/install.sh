#!/bin/bash
# 安装每日行业报告技能

echo "📦 安装 每日行业报告技能..."
echo "================================"

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 需要 Python3，请先安装"
    exit 1
fi

# 创建技能目录
SKILL_DIR="/opt/moltbot/skills/daily-industry-report"
if [ ! -d "$SKILL_DIR" ]; then
    echo "📁 创建技能目录: $SKILL_DIR"
    sudo mkdir -p "$SKILL_DIR"
fi

# 复制文件
echo "📄 复制技能文件..."
sudo cp -r ./* "$SKILL_DIR/"

# 设置权限
echo "🔧 设置执行权限..."
sudo chmod +x "$SKILL_DIR/daily_report.py"

# 创建报告目录
REPORT_DIR="/home/admin/clawd/reports"
mkdir -p "$REPORT_DIR"
echo "📁 创建报告目录: $REPORT_DIR"

# 创建软链接到PATH
if [ ! -f "/usr/local/bin/daily-report" ]; then
    echo "🔗 创建命令行快捷方式..."
    sudo ln -sf "$SKILL_DIR/daily_report.py" /usr/local/bin/daily-report
    sudo chmod +x /usr/local/bin/daily-report
fi

# 设置定时任务
echo "⏰ 设置定时任务..."
chmod +x setup_cron.sh
./setup_cron.sh

echo ""
echo "✅ 安装完成！"
echo ""
echo "🎯 使用方法："
echo "   在Moltbot中: /行业报告"
echo "   命令行: daily-report"
echo "   详细模式: daily-report 详细"
echo ""
echo "📊 跟踪的5大核心赛道："
echo "   1. 电网（电力设备、特高压、智能电网）"
echo "   2. 光伏（光伏设备、储能、逆变器）"
echo "   3. 半导体（芯片设计、制造、封测）"
echo "   4. AI（人工智能、算力、大模型）"
echo "   5. 新能源汽车（整车、电池、零部件）"
echo ""
echo "⏰ 定时报告："
echo "   工作日16:00自动提醒查看报告"
echo "   报告保存到: $REPORT_DIR/"
echo ""
echo "💡 提示：首次使用可能需要网络连接获取数据"