# 项目配置
import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"
FEATURES_DIR = PROJECT_ROOT / "data" / "features"
MODELS_DIR = PROJECT_ROOT / "models"
RESULTS_DIR = PROJECT_ROOT / "results"

# 创建目录
for d in [DATA_DIR, FEATURES_DIR, MODELS_DIR, RESULTS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ============== 板块配置 ==============
SECTORS = {
    # 科技
    '半导体': 'BK0429',
    '芯片': 'BK0539', 
    '人工智能': 'BK0559',
    '软件': 'BK0718',
    '通信设备': 'BK0448',
    
    # 消费
    '白酒': 'BK0896',
    '食品饮料': 'BK0438',
    '家电': 'BK0455',
    '医药': 'BK0465',
    '医疗器械': 'BK0738',
    
    # 周期
    '煤炭': 'BK0430',
    '钢铁': 'BK0479',
    '有色金属': 'BK0478',
    '化工': 'BK0482',
    '建材': 'BK0473',
    
    # 金融
    '银行': 'BK0475',
    '保险': 'BK0474',
    '证券': 'BK0473',
    '地产': 'BK0451',
    
    # 新能源
    '光伏': 'BK0532',
    '锂电池': 'BK0577',
    '储能': 'BK0748',
    '风电': 'BK0591',
    '新能源车': 'BK0900',
    
    # 制造
    '汽车': 'BK0481',
    '机械': 'BK0440',
    '军工': 'BK0490',
    '电子': 'BK0497',
}

# ============== 数据配置 ==============
# 训练日期范围
TRAIN_START_DATE = '20200101'
TRAIN_END_DATE = '20241231'

# 回看窗口 (交易日)
LOOKBACK_WINDOW = 20  # 约1个月

# 预测周期
PREDICT_HORIZON = 1  # 1=次日, 5=5日后

# 数据更新频率
DATA_UPDATE_TIME = '15:30'  # 收盘后更新

# ============== 特征配置 ==============
# 技术指标参数
TECHNICAL_PARAMS = {
    'ma_windows': [5, 10, 20, 60],
    'rsi_period': 14,
    'macd_fast': 12,
    'macd_slow': 26,
    'macd_signal': 9,
    'bollinger_window': 20,
    'atr_period': 14,
}

# 特征列表
FEATURE_COLUMNS = [
    # 价格特征
    'close', 'open', 'high', 'low', 'volume', 'amount',
    
    # 收益率特征
    'returns_1d', 'returns_5d', 'returns_20d',
    'returns_std_5d', 'returns_std_20d',
    
    # 均线特征
    'ma5', 'ma10', 'ma20', 'ma60',
    'ma5_diff', 'ma10_diff', 'ma20_diff',  # 乖离率
    
    # 技术指标
    'rsi', 'rsi_change',
    'macd', 'macd_signal', 'macd_hist',
    'kdj_k', 'kdj_d', 'kdj_j',
    'boll_upper', 'boll_lower', 'boll_width',
    'atr', 'atr_ratio',
    
    # 量能特征
    'volume_ma5', 'volume_ratio',
    'amount_ma5', 'amount_ratio',
    
    # 动量特征
    'momentum_5d', 'momentum_20d',
    
    # 波动特征
    'volatility_5d', 'volatility_20d',
]

# ============== 模型配置 ==============
# LSTM 参数
LSTM_CONFIG = {
    'input_size': len(FEATURE_COLUMNS),
    'hidden_size': 128,
    'num_layers': 2,
    'dropout': 0.3,
    'batch_size': 64,
    'learning_rate': 0.001,
    'epochs': 100,
    'early_stopping_patience': 15,
}

# XGBoost 参数
XGB_CONFIG = {
    'objective': 'binary:logistic',
    'eval_metric': 'auc',
    'max_depth': 6,
    'learning_rate': 0.05,
    'n_estimators': 500,
    'subsample': 0.8,
    'colsample_bytree': 0.8,
    'reg_alpha': 0.1,
    'reg_lambda': 0.1,
    'early_stopping_rounds': 50,
}

# LightGBM 参数 (备选)
LGB_CONFIG = {
    'objective': 'binary',
    'metric': 'auc',
    'boosting_type': 'gbdt',
    'num_leaves': 31,
    'learning_rate': 0.05,
    'feature_fraction': 0.9,
    'bagging_fraction': 0.8,
    'bagging_freq': 5,
    'verbose': -1,
    'n_estimators': 500,
}

# ============== 训练配置 ==============
# 交叉验证折数
CV_FOLDS = 5

# 训练/验证/测试比例
TRAIN_RATIO = 0.7
VALID_RATIO = 0.15
TEST_RATIO = 0.15

# 类别权重 (处理涨跌不平衡)
CLASS_WEIGHTS = {0: 1.0, 1: 1.2}  # 涨的时候权重稍高

# ============== 回测配置 ==============
BACKTEST_CONFIG = {
    'initial_capital': 1000000,  # 初始资金100万
    'commission_rate': 0.0003,   # 手续费万3
    'slippage': 0.001,           # 滑点千1
    'max_positions': 3,          # 最大持仓板块数
    'position_size': 0.3,        # 单板块仓位30%
    'stop_loss': 0.05,           # 止损5%
    'take_profit': 0.10,         # 止盈10%
}

# ============== 预测配置 ==============
# 信号阈值
SIGNAL_THRESHOLDS = {
    'strong_buy': 0.7,   # 强烈看多
    'buy': 0.6,          # 看多
    'neutral_high': 0.55,# 偏多
    'neutral_low': 0.45, # 偏空
    'sell': 0.4,         # 看空
    'strong_sell': 0.3,  # 强烈看空
}

# 置信度过滤
MIN_CONFIDENCE = 0.55  # 低于此值不交易

# ============== 推送配置 ==============
# 飞书 webhook (沿用已有的)
FEISHU_WEBHOOK = 'https://open.feishu.cn/open-apis/bot/v2/hook/0b263d0e-90fd-41f2-be9c-b01b1199fe90'

# 微信推送 (Server酱，需要配置)
SERVER_CHAN_KEY = os.getenv('SERVER_CHAN_KEY', '')

# ============== 日志配置 ==============
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
