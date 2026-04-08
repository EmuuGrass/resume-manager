#!/bin/bash
# 启动职业助手

echo "🎯 启动职业助手..."
echo "=" * 50

# 检查agent配置
echo "📋 检查agent配置..."
moltbot agents list | grep career

echo ""
echo "📁 工作空间: /home/admin/clawd/career-assistant"
echo "🤖 模型: deepseek-coder"
echo ""

# 显示可用技能
echo "🛠️ 可用技能:"
echo "1. 📄 简历分析 (resume-analyzer)"
echo "2. 🎤 面试教练 (interview-coach)"
echo ""

# 创建今日记忆文件
TODAY=$(date +%Y-%m-%d)
mkdir -p /home/admin/clawd/career-assistant/memory
touch /home/admin/clawd/career-assistant/memory/$TODAY.md

echo "📝 今日记忆文件已创建: memory/$TODAY.md"
echo ""

# 显示使用说明
echo "💡 使用说明:"
echo "1. 简历分析: python3 career-assistant/skills/resume-analyzer/resume_analyzer.py"
echo "2. 更多功能开发中..."
echo ""

echo "🎉 职业助手已就绪！"
echo "=" * 50