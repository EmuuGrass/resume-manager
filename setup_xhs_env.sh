#!/bin/bash
# 小红书自动发布系统 - 环境安装脚本
# 支持 CentOS/RHEL 系统

set -e

echo "=========================================="
echo "🚀 小红书自动发布系统 - 环境安装"
echo "=========================================="
echo ""

# 检测系统类型
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$NAME
    VERSION=$VERSION_ID
else
    echo "无法检测操作系统类型"
    exit 1
fi

echo "检测到系统: $OS $VERSION"
echo ""

# 安装 Python 依赖
echo "📦 安装 Python 依赖..."
pip install selenium schedule -q
if [ $? -eq 0 ]; then
    echo "✅ Python 依赖安装成功"
else
    echo "❌ Python 依赖安装失败"
    exit 1
fi

# 安装 Chrome 浏览器
echo ""
echo "🌐 安装 Chrome 浏览器..."

if [[ "$OS" == *"CentOS"* ]] || [[ "$OS" == *"Red Hat"* ]]; then
    # CentOS/RHEL 安装 Chrome
    sudo yum install -y wget unzip fontconfig
    
    # 下载并安装 Chrome
    CHROME_URL="https://dl.google.com/linux/direct/google-chrome-stable_current_x86_64.rpm"
    wget -q "$CHROME_URL" -O /tmp/google-chrome-stable.rpm
    sudo yum localinstall -y /tmp/google-chrome-stable.rpm || true
    
    # 安装依赖
    sudo yum install -y liberation-fonts xdg-utils
    
elif [[ "$OS" == *"Ubuntu"* ]] || [[ "$OS" == *"Debian"* ]]; then
    # Ubuntu/Debian 安装 Chrome
    wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
    sudo sh -c 'echo "deb http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google.list'
    sudo apt-get update
    sudo apt-get install -y google-chrome-stable
else
    echo "⚠️ 不支持自动安装的系统，请手动安装 Chrome"
    echo "   下载地址: https://www.google.com/chrome/"
fi

# 检查 Chrome 安装
if which google-chrome-stable >/dev/null 2>&1 || which google-chrome >/dev/null 2>&1; then
    echo "✅ Chrome 安装成功"
    CHROME_VERSION=$(google-chrome-stable --version 2>/dev/null || google-chrome --version 2>/dev/null)
    echo "   版本: $CHROME_VERSION"
else
    echo "⚠️ Chrome 可能未正确安装，请检查"
fi

# 安装 ChromeDriver
echo ""
echo "🔧 安装 ChromeDriver..."

# 获取 Chrome 版本
CHROME_VERSION=$(google-chrome-stable --version 2>/dev/null | awk '{print $3}' | cut -d. -f1 || \
                 google-chrome --version 2>/dev/null | awk '{print $3}' | cut -d. -f1)

if [ -z "$CHROME_VERSION" ]; then
    echo "⚠️ 无法获取 Chrome 版本，安装最新版 ChromeDriver"
    CHROMEDRIVER_URL="https://chromedriver.storage.googleapis.com/LATEST_RELEASE"
else
    echo "Chrome 主版本号: $CHROME_VERSION"
    CHROMEDRIVER_URL="https://chromedriver.storage.googleapis.com/LATEST_RELEASE_$CHROME_VERSION"
fi

# 下载 ChromeDriver
CHROMEDRIVER_VERSION=$(curl -s "$CHROMEDRIVER_URL")
if [ -z "$CHROMEDRIVER_VERSION" ]; then
    echo "⚠️ 无法获取 ChromeDriver 版本，使用默认版本"
    CHROMEDRIVER_VERSION="114.0.5735.90"
fi

echo "下载 ChromeDriver 版本: $CHROMEDRIVER_VERSION"

# 下载并解压
cd /tmp
rm -f chromedriver_linux64.zip
wget -q "https://chromedriver.storage.googleapis.com/$CHROMEDRIVER_VERSION/chromedriver_linux64.zip"
unzip -o chromedriver_linux64.zip
sudo mv -f chromedriver /usr/local/bin/
sudo chmod +x /usr/local/bin/chromedriver

# 验证安装
if which chromedriver >/dev/null 2>&1; then
    echo "✅ ChromeDriver 安装成功"
    chromedriver --version
else
    echo "❌ ChromeDriver 安装失败"
    exit 1
fi

# 安装中文字体
echo ""
echo "📝 安装中文字体..."
if [[ "$OS" == *"CentOS"* ]] || [[ "$OS" == *"Red Hat"* ]]; then
    sudo yum install -y wqy-zenhei-fonts || true
    sudo yum install -y fontconfig || true
elif [[ "$OS" == *"Ubuntu"* ]] || [[ "$OS" == *"Debian"* ]]; then
    sudo apt-get install -y fonts-wqy-zenhei || true
fi
echo "✅ 字体安装完成"

# 创建必要的目录
echo ""
echo "📁 创建必要目录..."
mkdir -p logs
mkdir -p xhs_images
mkdir -p xhs_videos
echo "✅ 目录创建完成"

# 验证安装
echo ""
echo "=========================================="
echo "🔍 验证安装"
echo "=========================================="
echo ""

# 检查 Python 版本
python3 --version

# 检查 Selenium
python3 -c "import selenium; print(f'Selenium: {selenium.__version__}')"

# 检查 Chrome
if which google-chrome-stable >/dev/null 2>&1; then
    google-chrome-stable --version
elif which google-chrome >/dev/null 2>&1; then
    google-chrome --version
fi

# 检查 ChromeDriver
chromedriver --version

echo ""
echo "=========================================="
echo "🎉 安装完成！"
echo "=========================================="
echo ""
echo "快速开始："
echo ""
echo "1. 测试登录（首次需要扫码）："
echo "   python3 xiaohongshu_poster.py --type image --title '测试' --content '测试内容' --images test.jpg"
echo ""
echo "2. 发布图文笔记："
echo "   python3 xiaohongshu_poster.py \\"
echo "       --type image \\"
echo "       --title '今天的分享' \\"
echo "       --content '这是我的分享内容' \\"
echo "       --images /path/to/image.jpg \\"
echo "       --topics '生活,分享'"
echo ""
echo "详细文档请查看: XIAOHONGSHU_GUIDE.md"
echo ""
