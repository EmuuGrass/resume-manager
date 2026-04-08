#!/bin/bash
# 安装A股板块涨跌排行技能

echo "📦 安装 A股板块涨跌排行技能..."
echo "================================"

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 需要 Python3，请先安装"
    exit 1
fi

# 检查requests库
if ! python3 -c "import requests" &> /dev/null; then
    echo "📥 安装 requests 库..."
    pip3 install requests
fi

# 创建技能目录
SKILL_DIR="/opt/moltbot/skills/stock-sectors"
if [ ! -d "$SKILL_DIR" ]; then
    echo "📁 创建技能目录: $SKILL_DIR"
    sudo mkdir -p "$SKILL_DIR"
fi

# 复制文件
echo "📄 复制技能文件..."
sudo cp -r ./* "$SKILL_DIR/"

# 设置权限
echo "🔧 设置执行权限..."
sudo chmod +x "$SKILL_DIR/stock_sectors.py"

# 创建软链接到PATH
if [ ! -f "/usr/local/bin/stock-sectors" ]; then
    echo "🔗 创建命令行快捷方式..."
    sudo ln -sf "$SKILL_DIR/stock_sectors.py" /usr/local/bin/stock-sectors
    sudo chmod +x /usr/local/bin/stock-sectors
fi

# 测试技能
echo "🧪 测试技能..."
python3 stock_sectors.py --help

echo ""
echo "✅ 安装完成！"
echo ""
echo "🎯 使用方法："
echo "   在Moltbot中: /板块排行"
echo "   命令行: stock-sectors"
echo "   详细模式: stock-sectors 详细"
echo ""
echo "📊 技能特性："
echo "   • 实时A股板块数据"
echo "   • 上涨/下跌排行"
echo "   • 领涨股分析"
echo "   • 投资建议"
echo ""
echo "💡 提示：首次使用可能需要网络连接获取数据"