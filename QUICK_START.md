# 🚀 A股板块涨跌排行技能 - 快速开始

## 📦 已创建的技能文件

```
/home/admin/clawd/skills/stock-sectors/
├── SKILL.md                    # 技能说明
├── 技能说明.md                 # 详细中文说明
├── stock_sectors.py           # 主程序
├── install.sh                 # 安装脚本
├── moltbot-skill.json         # 技能配置
└── README.md                  # 使用说明
```

## 🎯 技能特性

✅ **实时数据**：从东方财富获取最新板块数据  
✅ **智能排序**：自动按涨跌幅排序  
✅ **领涨分析**：显示每个板块的领涨股票  
✅ **市场统计**：统计上涨/下跌板块数量  
✅ **投资建议**：基于数据提供操作建议  
✅ **缓存优化**：5分钟缓存，减少API调用  

## 🔧 安装方法

### 方法1：快速安装
```bash
cd /home/admin/clawd/skills/stock-sectors
./install.sh
```

### 方法2：手动安装
```bash
# 1. 复制到Moltbot技能目录
sudo cp -r /home/admin/clawd/skills/stock-sectors /opt/moltbot/skills/

# 2. 安装依赖
pip3 install requests

# 3. 设置权限
sudo chmod +x /opt/moltbot/skills/stock-sectors/stock_sectors.py
```

## 🚀 使用方法

### 在Moltbot中使用
```
/板块排行      # 查看板块涨跌排行
/板块排行 详细  # 显示详细信息
/板块排行 刷新  # 强制刷新数据
/板块排行 帮助  # 显示帮助信息
```

### 命令行使用
```bash
# 直接运行
python3 /home/admin/clawd/skills/stock-sectors/stock_sectors.py

# 使用别名（安装后）
stock-sectors
stock-sectors 详细
stock-sectors 刷新
```

### 别名支持
```
/板块排行      # 主命令
/板块行情      # 别名1
/sectors       # 别名2（英文）
/stock-sectors # 别名3（完整）
```

## 📊 输出示例

```
📊 A股板块涨跌排行 - 2026-02-09 19:41
======================================================================

🚀 今日上涨前十板块:
----------------------------------------------------------------------
 1. 文化传媒 +4.79%  领涨: 欢瑞世纪 (9.99%)
 2. 光伏设备 +4.55%  领涨: 协鑫集成 (10.04%)
 ...

📉 今日下跌前十板块:
----------------------------------------------------------------------
 1. 电力行业 +0.61%
 2. 酿酒行业 +0.59%
 ...

📈 板块统计: 上涨84个, 下跌2个, 平均涨跌1.55%

🎯 投资建议:
   📈 市场情绪积极，可适当参与强势板块
   🔥 热点板块: 文化传媒, 光伏设备, 玻璃玻纤
```

## 🎨 高级功能

### 1. 详细模式
```bash
/板块排行 详细
```
显示额外信息：成交额、换手率等

### 2. 强制刷新
```bash
/板块排行 刷新
```
跳过缓存，获取最新数据

### 3. 投资建议
自动根据以下因素生成建议：
- 板块涨幅分布
- 资金流向
- 市场情绪
- 领涨股表现

## 🔧 技术配置

### 数据源
- **主API**：东方财富 `push2.eastmoney.com`
- **更新频率**：实时（交易时间）
- **缓存时间**：5分钟

### 错误处理
- 网络超时自动重试
- API失败时给出友好提示
- 支持离线缓存

## 📈 使用场景

### 1. 开盘前准备
```bash
# 查看前一日板块表现
/板块排行
```

### 2. 盘中监控
```bash
# 实时跟踪热点
/板块排行 刷新
```

### 3. 投资决策
```bash
# 获取投资建议
/板块排行 详细
```

## 🐛 故障排除

### 问题1：无法获取数据
```bash
# 检查网络
ping push2.eastmoney.com

# 检查API状态
curl -I "http://push2.eastmoney.com/api/qt/clist/get"
```

### 问题2：Python依赖缺失
```bash
# 安装requests
pip3 install requests

# 或使用系统包管理器
sudo apt-get install python3-requests
```

### 问题3：权限问题
```bash
# 设置执行权限
chmod +x stock_sectors.py

# 检查Moltbot技能目录权限
ls -la /opt/moltbot/skills/
```

## 📚 扩展开发

### 添加新功能
1. 修改 `stock_sectors.py` 中的 `format_output` 方法
2. 添加新的API接口
3. 扩展投资建议逻辑

### 集成到其他系统
```python
from stock_sectors import StockSectorsSkill

skill = StockSectorsSkill()
result = skill.run(["详细"])
print(result)
```

## 📞 支持与反馈

- **问题反馈**：通过Moltbot会话
- **功能建议**：修改技能文件后提交PR
- **数据问题**：检查东方财富API状态

---

## 🎉 恭喜！技能创建完成

现在你有了一个完整的A股板块涨跌排行技能，可以：

1. ✅ 随时查看板块行情
2. ✅ 快速发现市场热点  
3. ✅ 获取投资建议
4. ✅ 辅助投资决策

**下班后也可以随时使用这个技能跟踪市场了！** 🎯