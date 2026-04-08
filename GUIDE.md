# 📈 股票板块涨跌预测系统 - 使用指南

## 系统架构

```
数据采集 (AKShare) → 特征工程 → 多模型预测 → 集成决策 → 交易信号
```

### 核心模块

| 模块 | 功能 | 文件 |
|------|------|------|
| 数据采集 | AKShare获取板块行情 | `data/fetcher.py` |
| 特征工程 | 技术指标+情绪因子 | `features/technical.py`, `features/sentiment.py` |
| LSTM模型 | 时序预测 | `models/lstm_model.py` |
| XGBoost | 树模型预测 | `models/xgb_model.py` |
| 回测引擎 | 策略验证 | `backtest/backtester.py` |
| 预测推送 | 飞书/微信推送 | `predict.py` |

---

## 快速开始

### 1. 安装依赖

```bash
cd stock_predictor
pip install -r requirements.txt
```

### 2. 下载历史数据

```bash
python -c "from data.fetcher import DataFetcher; DataFetcher().download_all_data()"
```

数据会保存到 `data/raw/sector_data.parquet`

### 3. 训练模型

```bash
# 训练所有模型
python train.py --model all

# 只训练 XGBoost
python train.py --model xgboost
```

模型会保存到 `models/` 目录：
- `lstm_best.pt` - LSTM模型
- `xgboost.pkl` - XGBoost模型
- `lightgbm.txt` - LightGBM模型

### 4. 运行回测

```bash
# 回测 2023-2024年
python backtest_run.py --start 20230101 --end 20241231

# 对比不同策略
python backtest_run.py --start 20230101 --end 20241231 --compare
```

### 5. 生成预测

```bash
# 今日预测
python predict.py

# 推送结果
python predict.py --push

# 使用特定模型
python predict.py --method xgboost
```

---

## 一键盘部署

```bash
# 运行完整流程
python quickstart.py
```

---

## 定时任务设置

### 使用系统 Cron

```bash
# 生成配置
python setup_cron.py --generate-file

# 添加到系统
crontab cron_config.txt
```

### 推荐的定时任务

| 时间 | 任务 | 说明 |
|------|------|------|
| 15:35 | 数据更新 | 收盘后更新行情 |
| 11:00 | 上午预测 | 生成并推送预测 |
| 14:00 | 下午预测 | 生成并推送预测 |
| 周日20:00 | 模型训练 | 重训练所有模型 |

---

## 配置文件说明

编辑 `config.py` 来自定义：

### 关注的板块

```python
SECTORS = {
    '半导体': 'BK0429',
    '白酒': 'BK0896',
    # ... 添加你关注的板块
}
```

### 模型参数

```python
# LSTM参数
LSTM_CONFIG = {
    'hidden_size': 128,
    'num_layers': 2,
    'epochs': 100,
}

# XGBoost参数
XGB_CONFIG = {
    'max_depth': 6,
    'learning_rate': 0.05,
}
```

### 回测参数

```python
BACKTEST_CONFIG = {
    'initial_capital': 1000000,  # 初始资金
    'max_positions': 3,          # 最多持仓板块数
    'position_size': 0.3,        # 单板块仓位30%
    'stop_loss': 0.05,           # 止损5%
    'take_profit': 0.10,         # 止盈10%
}
```

---

## 预测结果解读

### 输出示例

```
📊 板块预测报告 - 2026-02-04
========================================

🎯 市场情绪: 中性 (0.52)

📈 看多板块 (Top 5):
🔥 半导体: 72.5% (强烈看多)
📊 人工智能: 65.3% (看多)
📊 新能源车: 61.2% (看多)

📉 看空板块 (Top 5):
⚠️ 房地产: 28.4% (强烈看空)
📊 银行: 42.1% (看空)
```

### 信号说明

| 概率 | 信号 | 建议 |
|------|------|------|
| > 70% | 强烈看多 | 重点关注 |
| 60-70% | 看多 | 适当配置 |
| 55-60% | 偏多 | 观望为主 |
| 45-55% | 中性 | 不参与 |
| 40-45% | 偏空 | 观望为主 |
| 30-40% | 看空 | 回避 |
| < 30% | 强烈看空 | 警惕风险 |

---

## 常见问题

### Q: AKShare 数据获取失败？

A: 尝试以下方法：
```python
import akshare as ak
ak.__version__  # 检查版本

# 升级
pip install --upgrade akshare
```

### Q: LSTM 训练很慢？

A: 
- 如果有GPU，PyTorch会自动使用
- 可以减小 `hidden_size` 或 `epochs`
- 可以先只训练 XGBoost (速度快)

### Q: 如何添加更多板块？

A: 在 `config.py` 的 `SECTORS` 中添加：
```python
SECTORS = {
    '你的板块': '板块代码',
    # ...
}
```

板块代码可以在东方财富网站找到。

### Q: 预测准确率如何？

A: 预期表现：
- 准确率: 55-60%
- 回测年化: 15-25%
- 夏普比率: 1.0-1.5

> ⚠️ 历史表现不代表未来收益

---

## 系统优化建议

### 1. 特征优化
- 加入更多宏观因子 (利率、汇率)
- 加入资金流向数据
- 加入社交媒体情绪

### 2. 模型优化
- 尝试 Transformer 架构
- 添加注意力机制
- 使用更大的回看窗口

### 3. 策略优化
- 加入动态仓位管理
- 加入板块轮动策略
- 加入大盘择时

---

## 项目结构

```
stock_predictor/
├── README.md                 # 本文件
├── config.py                 # 配置文件
├── requirements.txt          # 依赖
├── quickstart.py            # 快速开始
├── setup_cron.py            # 定时任务配置
├── train.py                 # 训练脚本
├── predict.py               # 预测脚本
├── backtest_run.py          # 回测脚本
├── data/
│   ├── fetcher.py          # 数据采集
│   ├── storage.py          # 数据存储
│   └── raw/                # 原始数据
├── features/
│   ├── technical.py        # 技术指标
│   ├── sentiment.py        # 情绪因子
│   └── __init__.py
├── models/
│   ├── lstm_model.py       # LSTM
│   ├── xgb_model.py        # XGBoost/LightGBM
│   └── __init__.py
├── backtest/
│   ├── backtester.py       # 回测引擎
│   └── __init__.py
├── utils/
│   └── __init__.py
├── models/                 # 保存的训练模型
├── results/                # 回测结果
└── logs/                   # 日志文件
```

---

## 风险提示

> ⚠️ **免责声明**
> 
> 本系统仅供学习和研究使用，不构成任何投资建议。
> 
> 股票市场存在风险，过往表现不代表未来收益。使用本系统进行实盘交易需自行承担风险。

---

## 技术支持

- AKShare文档: https://akshare.xyz/
- 东方财富板块: https://quote.eastmoney.com/center/
- PyTorch文档: https://pytorch.org/docs/

---

## 更新日志

### v1.0 (2026-02-04)
- 初始版本发布
- 支持 LSTM + XGBoost + LightGBM
- 支持多板块预测
- 支持飞书/微信推送
- 完整回测框架
