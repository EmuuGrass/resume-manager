#!/bin/bash
# 自动发送行业报告到飞书

cd "$(dirname "$0")"

echo "📈 开始自动发送行业报告..."
echo "📅 时间: $(date '+%Y-%m-%d %H:%M:%S')"

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3未安装"
    exit 1
fi

# 检查配置文件
if [ ! -f "../../.feishu_config" ]; then
    echo "⚠️  配置文件不存在，使用默认Webhook地址"
    FEISHU_WEBHOOK="https://open.feishu.cn/open-apis/bot/v2/hook/0b263d0e-90fd-41f2-be9c-b01b1199fe90"
else
    # 读取配置文件
    source ../../.feishu_config
    FEISHU_WEBHOOK="$FEISHU_WEBHOOK_URL"
fi

echo "🔗 Webhook地址: ${FEISHU_WEBHOOK:0:30}..."

# 生成报告
echo "📊 生成行业报告..."
REPORT_CONTENT=$(python3 daily_report.py)

# 发送报告
echo "📤 发送报告到飞书..."
python3 -c "
import requests
import json
from datetime import datetime

webhook = '$FEISHU_WEBHOOK'
report = '''$REPORT_CONTENT'''

# 创建消息
message = {
    'msg_type': 'interactive',
    'card': {
        'config': {
            'wide_screen_mode': True
        },
        'header': {
            'title': {
                'tag': 'plain_text',
                'content': '📈 每日行业报告'
            },
            'template': 'wathet'
        },
        'elements': [
            {
                'tag': 'markdown',
                'content': report[:1800] + ('...' if len(report) > 1800 else '')
            },
            {
                'tag': 'hr'
            },
            {
                'tag': 'note',
                'elements': [
                    {
                        'tag': 'plain_text',
                        'content': f'📅 {datetime.now().strftime(\"%Y-%m-%d %H:%M\")} | 自动发送'
                    }
                ]
            }
        ]
    }
}

# 发送请求
try:
    import requests
    response = requests.post(webhook, json=message, timeout=10)
    if response.status_code == 200:
        result = response.json()
        if result.get('code') == 0:
            print('✅ 报告发送成功')
        else:
            print(f'❌ 飞书错误: {result}')
    else:
        print(f'❌ HTTP错误: {response.status_code}')
except Exception as e:
    print(f'❌ 发送失败: {str(e)}')
"

echo "🎉 自动发送完成"