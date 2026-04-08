#!/bin/bash
cd "$(dirname "$0")"

# 检查是否已经在运行
if pgrep -f "python3 app.py" > /dev/null; then
    echo "服务已在运行"
    echo "访问地址: http://localhost:5000"
    exit 0
fi

# 启动服务
nohup python3 app.py > flask.log 2>&1 &
sleep 2

# 检查启动状态
if curl -s http://127.0.0.1:5000 > /dev/null; then
    echo "✅ 简历管理系统已启动"
    echo "访问地址: http://localhost:5000"
else
    echo "❌ 启动失败，查看 flask.log"
    cat flask.log
fi
