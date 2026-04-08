# 股票板块涨跌预测系统

## 项目结构
```
stock_predictor/
├── config.py           # 配置文件
├── data/
│   ├── fetcher.py      # 数据采集
│   └── storage.py      # 数据存储
├── features/
│   ├── technical.py    # 技术指标
│   ├── fundamental.py  # 基本面因子
│   └── sentiment.py    # 情绪因子
├── models/
│   ├── lstm_model.py   # LSTM模型
│   ├── xgb_model.py    # XGBoost模型
│   └── ensemble.py     # 模型集成
├── backtest/
│   └── backtester.py   # 回测框架
├── utils/
│   └── helpers.py      # 工具函数
├── train.py            # 训练脚本
├── predict.py          # 预测脚本
├── backtest_run.py     # 回测脚本
└── requirements.txt    # 依赖
```

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 下载历史数据
```bash
python -c "from data.fetcher import DataFetcher; DataFetcher().download_all_data()"
```

### 3. 训练模型
```bash
python train.py --model all --epochs 100
```

### 4. 回测
```bash
python backtest_run.py --start 20230101 --end 20241231
```

### 5. 生成今日预测
```bash
python predict.py --date today
```

## 配置说明

修改 `config.py` 中的参数：
- `SECTORS`: 关注的板块列表
- `TRAIN_START_DATE`: 训练开始日期
- `LOOKBACK_WINDOW`: 回看窗口天数
- `PREDICT_HORIZON`: 预测周期 (1=次日, 5=下周)

## 定时任务

在 crontab 中添加：
```
# 每日收盘后更新数据和预测
30 15 * * 1-5 cd /path/to/stock_predictor && python predict.py --push
```
