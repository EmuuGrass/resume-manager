"""
训练脚本 - 训练所有模型
"""
import argparse
import logging
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from data.fetcher import DataFetcher
from features.technical import FeaturePipeline
from models.xgb_model import XGBoostTrainer, LightGBMTrainer, ModelEnsemble
from config import MODELS_DIR, FEATURES_DIR

# 可选导入LSTM (需要torch)
try:
    from models.lstm_model import LSTMTrainer
    LSTM_AVAILABLE = True
except ImportError:
    LSTM_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("PyTorch未安装，LSTM模型不可用")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def train_lstm(features_df, save_path):
    """训练 LSTM 模型"""
    if not LSTM_AVAILABLE:
        logger.error("PyTorch未安装，跳过LSTM训练")
        return None
    
    logger.info("\n" + "="*50)
    logger.info("训练 LSTM 模型")
    logger.info("="*50)
    
    from features.technical import FeaturePipeline
    
    pipeline = FeaturePipeline()
    X, y, info = pipeline.create_sequences(features_df)
    
    if len(X) == 0:
        logger.error("没有足够的序列数据训练LSTM")
        return None
    
    logger.info(f"序列数据: X={X.shape}, y={y.shape}")
    logger.info(f"涨跌分布: 涨={(y==1).sum()}, 跌={(y==0).sum()}")
    
    trainer = LSTMTrainer()
    train_loader, val_loader, test_loader = trainer.prepare_data(X, y)
    
    trainer.build_model(input_size=X.shape[2])
    history = trainer.train(train_loader, val_loader, save_path=save_path)
    
    # 测试集评估
    test_loss, test_acc = trainer.evaluate(test_loader)
    logger.info(f"LSTM 测试集准确率: {test_acc:.4f}")
    
    return trainer


def train_xgboost(features_df, save_path):
    """训练 XGBoost 模型"""
    logger.info("\n" + "="*50)
    logger.info("训练 XGBoost 模型")
    logger.info("="*50)
    
    trainer = XGBoostTrainer()
    X_train, X_test, y_train, y_test, feature_cols = trainer.prepare_data(features_df)
    
    logger.info(f"训练数据: {X_train.shape}, 测试数据: {X_test.shape}")
    logger.info(f"涨跌分布: 训练集 涨={(y_train==1).sum()}, 跌={(y_train==0).sum()}")
    
    trainer.train(X_train, y_train)
    results = trainer.evaluate(X_test, y_test)
    trainer.save_model(save_path)
    
    # 打印特征重要性 Top 10
    if trainer.feature_importance is not None:
        logger.info("\nTop 10 重要特征:")
        for idx, row in trainer.feature_importance.head(10).iterrows():
            feat_idx = int(row['feature'])
            feat_name = feature_cols[feat_idx]
            logger.info(f"  {feat_name}: {row['importance']:.4f}")
    
    return trainer


def train_lightgbm(features_df, save_path):
    """训练 LightGBM 模型"""
    logger.info("\n" + "="*50)
    logger.info("训练 LightGBM 模型")
    logger.info("="*50)
    
    trainer = LightGBMTrainer()
    X, y, feature_cols = trainer.prepare_data(features_df)
    
    # 时序划分
    split_idx = int(len(X) * 0.8)
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    logger.info(f"训练数据: {X_train.shape}, 测试数据: {X_test.shape}")
    
    trainer.train(X_train, y_train, X_test, y_test)
    results = trainer.evaluate(X_test, y_test)
    trainer.save_model(save_path)
    
    return trainer


def train_ensemble(models, X_test, y_test):
    """训练集成模型"""
    logger.info("\n" + "="*50)
    logger.info("评估集成模型")
    logger.info("="*50)
    
    ensemble = ModelEnsemble()
    
    for name, model in models.items():
        if model is not None:
            ensemble.add_model(name, model, weight=1.0)
    
    results = ensemble.evaluate(X_test, y_test)
    
    return ensemble


def main():
    parser = argparse.ArgumentParser(description='训练股票预测模型')
    parser.add_argument('--model', type=str, default='all', 
                       choices=['all', 'lstm', 'xgboost', 'lightgbm'],
                       help='要训练的模型')
    parser.add_argument('--data', type=str, default=None,
                       help='数据文件路径 (默认从data/fetcher加载)')
    parser.add_argument('--skip-features', action='store_true',
                       help='跳过特征计算，直接加载已有特征')
    
    args = parser.parse_args()
    
    # 加载数据
    fetcher = DataFetcher()
    
    if args.data:
        df = fetcher.load_data(args.data)
    else:
        df = fetcher.load_data('sector_data.csv')
    
    if df.empty:
        logger.error("没有数据，请先运行数据下载")
        logger.info("运行: python -c \"from data.fetcher import DataFetcher; DataFetcher().download_all_data()\"")
        return
    
    logger.info(f"加载数据: {len(df)} 条记录")
    
    # 特征工程
    if args.skip_features:
        import pandas as pd
        features_path = Path(FEATURES_DIR) / 'features.csv'
        if features_path.exists():
            features_df = pd.read_csv(features_path, encoding='utf-8-sig')
            logger.info(f"加载已有特征: {len(features_df)} 条")
        else:
            logger.error("没有找到特征文件")
            return
    else:
        pipeline = FeaturePipeline()
        features_df = pipeline.process_all_sectors(df, save=True)
        logger.info(f"特征计算完成: {len(features_df)} 条")
    
    if features_df.empty:
        logger.error("特征数据为空")
        return
    
    # 训练模型
    models = {}
    
    if args.model in ['all', 'lstm']:
        models['lstm'] = train_lstm(features_df, f"{MODELS_DIR}/lstm_best.pt")
    
    if args.model in ['all', 'xgboost']:
        models['xgboost'] = train_xgboost(features_df, f"{MODELS_DIR}/xgboost.pkl")
    
    if args.model in ['all', 'lightgbm']:
        models['lightgbm'] = train_lightgbm(features_df, f"{MODELS_DIR}/lightgbm.txt")
    
    logger.info("\n" + "="*50)
    logger.info("训练完成!")
    logger.info("="*50)
    logger.info(f"模型已保存到: {MODELS_DIR}")


if __name__ == '__main__':
    main()
