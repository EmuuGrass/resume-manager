#!/bin/bash
# Agent Manager - 快速创建专业助手

echo "🎯 Moltbot 专业助手管理器"
echo "=========================="
echo "1. 技术开发助手 (coder)"
echo "2. 投资分析助手 (investor)"  
echo "3. 学习研究助手 (learner)"
echo "4. 生活管理助手 (life)"
echo "5. 查看所有可用助手"
echo "=========================="

read -p "请选择助手 (1-5): " choice

case $choice in
    1)
        read -p "请输入开发任务: " task
        echo "🚀 启动技术开发助手..."
        moltbot sessions spawn --agent-id coder --task "$task"
        ;;
    2)
        read -p "请输入投资分析任务: " task
        echo "📈 启动投资分析助手..."
        moltbot sessions spawn --agent-id investor --task "$task"
        ;;
    3)
        read -p "请输入学习研究任务: " task
        echo "📚 启动学习研究助手..."
        moltbot sessions spawn --agent-id learner --task "$task"
        ;;
    4)
        read -p "请输入生活管理任务: " task
        echo "🏠 启动生活管理助手..."
        moltbot sessions spawn --agent-id life --task "$task"
        ;;
    5)
        echo "📋 可用助手列表:"
        moltbot agents list
        ;;
    *)
        echo "❌ 无效选择"
        ;;
esac