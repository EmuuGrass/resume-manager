#!/usr/bin/env python3
"""
高级模型 - 使用更复杂的特征工程
"""
import argparse
import logging
import sys
from pathlib import Path
import pandas as pd
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))

from data.fetcher import DataFetcher, DATA_DIR, MODELS_DIR, FEATURES_DIR
from features.technical import FeaturePipeline

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def create_advanced_features(df):
    """创建高级特征"""
    logger.info("创建高级特征...")
    
    features_list = []
    
    for sector in df['sector'].unique():
        sector_df = df[df['sector'] == sector].sort_values('date').copy()
        
        # 价格动量特征
        for window in [3, 5, 10, 20, 60]:
            sector_df[f'returns_{window}d'] = sector_df['close'].pct_change(window)
            sector_df[f'volatility_{window}d'] = sector_df['close'].pct_change().rolling(window).std()
        
        # 趋势特征
        sector_df['trend_5d'] = (sector_df['close'] > sector_df['close'].shift(5)).astype(int)
        sector_df['trend_20d'] = (sector_df['close'] > sector_df['close'].shift(20)).astype(int)
        
        # 均线交叉
        sector_df['ma5'] = sector_df['close'].rolling(5).mean()
        sector_df['ma20'] = sector_df['close'].rolling(20).mean()
        sector_df['ma_cross'] = (sector_df['ma5'] > sector_df['ma20']).astype(int)
        
        # RSI
        delta = sector_df['close'].diff()
        gain = delta.where(delta > 0, 0).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain / loss
        sector_df['rsi'] = 100 - (100 / (1 + rs))
        sector_df['rsi_norm'] = sector_df['rsi'] / 50  # 归一化
        
        # MACD
        ema12 = sector_df['close'].ewm(span=12).mean()
        ema26 = sector_df['close'].ewm(span=26).mean()
        sector_df['macd'] = ema12 - ema26
        sector_df['macd_signal'] = sector_df['macd'].ewm(span=9).mean()
        sector_df['macd_hist'] = sector_df['macd'] - sector_df['macd_signal']
        
        # 布林带位置
        ma20 = sector_df['close'].rolling(20).mean()
        std20 = sector_df['close'].rolling(20).std()
        sector_df['boll_upper'] = ma20 + 2 * std20
        sector_df['boll_lower'] = ma20 - 2 * std20
        sector_df['boll_position'] = (sector_df['close'] - sector_df['boll_lower']) / (sector_df['boll_upper'] - sector_df['boll_lower'])
        
        # 成交量特征
        sector_df['volume_ratio'] = sector_df['volume'] / sector_df['volume'].rolling(20).mean()
        sector_df['volume_trend'] = (sector_df['volume'] > sector_df['volume'].shift(1)).astype(int)
        
        # 技术形态特征
        # 是否创新高
        sector_df['new_high_20d'] = (sector_df['close'] == sector_df['close'].rolling(20).max()).astype(int)
        sector_df['new_low_20d'] = (sector_df['close'] == sector_df['close'].rolling(20).min()).astype(int)
        
        # 日内波动
        sector_df['intraday_range'] = (sector_df['high'] - sector_df['low']) / sector_df['close']
        
        # 跳空缺口
        sector_df['gap'] = (sector_df['open'] - sector_df['close'].shift(1)) / sector_df['close'].shift(1)
        
        # 历史统计特征
        for window in [5, 20]:
            sector_df[f'max_return_{window}d'] = sector_df['close'].pct_change(window).rolling(60).max()
            sector_df[f'min_return_{window}d'] = sector_df['close'].pct_change(window).rolling(60).min()
        
        features_list.append(sector_df)
    
    combined = pd.concat(features_list, ignore_index=True)
    
    # 添加市场相对特征 (相对于所有板块平均)
    combined['daily_return'] = combined['close'].pct_change()
    daily_avg = combined.groupby('date')['daily_return'].mean().reset_index()
    daily_avg.columns = ['date', 'market_return']
    combined = combined.merge(daily_avg, on='date', how='left')
    combined['relative_return'] = combined['daily_return'] - combined['market_return']
    
    # 选择特征列
    feature_cols = [
        'returns_3d', 'returns_5d', 'returns_10d', 'returns_20d', 'returns_60d',
        'volatility_5d', 'volatility_20d',
        'trend_5d', 'trend_20d', 'ma_cross',
        'rsi', 'rsi_norm', 'macd', 'macd_signal', 'macd_hist',
        'boll_position', 'volume_ratio', 'volume_trend',
        'new_high_20d', 'new_low_20d', 'intraday_range', 'gap',
        'max_return_5d', 'min_return_5d',
        'relative_return'
    ]
    
    # 删除NaN
    combined = combined.dropna(subset=feature_cols)
    
    logger.info(f"高级特征创建完成: {len(combined)} 条")
    logger.info(f"特征数: {len(feature_cols)}")
    
    return combined, feature_cols


class GradientBoostingModel:
    """梯度提升模型 (简化版)"""
    
    def __init__(self, n_estimators=50, learning_rate=0.1, max_depth=3):
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.max_depth = max_depth
        self.trees = []
        self.initial_prediction = None
    
    def _sigmoid(self, x):
        """Sigmoid函数"""
        return 1 / (1 + np.exp(-np.clip(x, -500, 500)))
    
    def _log_loss_gradient(self, y, pred):
        """计算负梯度 (残差)"""
        return y - self._sigmoid(pred)
    
    def _fit_tree(self, X, residuals):
        """拟合一棵回归树"""
        # 简化的树拟合 - 找最佳分割点
        best_gain = -np.inf
        best_feature = None
        best_threshold = None
        best_left_value = None
        best_right_value = None
        
        n_features = X.shape[1]
        feature_indices = np.random.choice(n_features, size=min(10, n_features), replace=False)
        
        for feature_idx in feature_indices:
            thresholds = np.percentile(X[:, feature_idx], [25, 50, 75])
            for threshold in thresholds:
                left_mask = X[:, feature_idx] <= threshold
                right_mask = ~left_mask
                
                if left_mask.sum() < 10 or right_mask.sum() < 10:
                    continue
                
                left_residuals = residuals[left_mask]
                right_residuals = residuals[right_mask]
                
                # 计算方差减少
                var_before = np.var(residuals)
                var_after = (len(left_residuals) * np.var(left_residuals) + 
                           len(right_residuals) * np.var(right_residuals)) / len(residuals)
                gain = var_before - var_after
                
                if gain > best_gain:
                    best_gain = gain
                    best_feature = feature_idx
                    best_threshold = threshold
                    best_left_value = np.mean(left_residuals)
                    best_right_value = np.mean(right_residuals)
        
        return {
            'feature': best_feature,
            'threshold': best_threshold,
            'left_value': best_left_value,
            'right_value': best_right_value
        }
    
    def _predict_tree(self, x, tree):
        """单棵树预测"""
        if x[tree['feature']] <= tree['threshold']:
            return tree['left_value']
        return tree['right_value']
    
    def fit(self, X, y):
        """训练模型"""
        logger.info(f"训练梯度提升模型 ({self.n_estimators}轮)...")
        
        # 初始预测 (log odds)
        p = np.mean(y)
        self.initial_prediction = np.log(p / (1 - p)) if p > 0 and p < 1 else 0
        current_pred = np.full(len(y), self.initial_prediction)
        
        for i in range(self.n_estimators):
            # 计算残差
            residuals = self._log_loss_gradient(y, current_pred)
            
            # 拟合残差
            tree = self._fit_tree(X, residuals)
            self.trees.append(tree)
            
            # 更新预测
            for j in range(len(X)):
                current_pred[j] += self.learning_rate * self._predict_tree(X[j], tree)
            
            if (i + 1) % 10 == 0:
                # 计算当前准确率
                proba = self._sigmoid(current_pred)
                pred = (proba > 0.5).astype(int)
                acc = np.mean(pred == y)
                logger.info(f"  轮次 {i+1}/{self.n_estimators}, 准确率: {acc:.4f}")
        
        return self
    
    def predict_proba(self, X):
        """预测概率"""
        predictions = np.full(len(X), self.initial_prediction)
        
        for tree in self.trees:
            for i in range(len(X)):
                predictions[i] += self.learning_rate * self._predict_tree(X[i], tree)
        
        proba = self._sigmoid(predictions)
        return np.column_stack([1 - proba, proba])
    
    def save(self, path):
        """保存模型"""
        import pickle
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'wb') as f:
            pickle.dump({
                'trees': self.trees,
                'n_estimators': self.n_estimators,
                'learning_rate': self.learning_rate,
                'max_depth': self.max_depth,
                'initial_prediction': self.initial_prediction
            }, f)
        logger.info(f"模型已保存: {path}")


def train_advanced(df, save_path=None):
    """训练高级模型"""
    logger.info(f"\n{'='*60}")
    logger.info("训练高级模型")
    logger.info(f"{'='*60}")
    
    # 创建高级特征
    features_df, feature_cols = create_advanced_features(df)
    
    # 准备标签
    features_df['target'] = (features_df.groupby('sector')['close'].shift(-1) > features_df['close']).astype(int)
    
    # 删除NaN
    features_df = features_df.dropna(subset=feature_cols + ['target'])
    
    X = features_df[feature_cols].values.astype(float)
    y = features_df['target'].values
    
    logger.info(f"样本数: {len(X)}, 特征数: {X.shape[1]}")
    logger.info(f"涨跌分布: 涨={(y==1).sum()}, 跌={(y==0).sum()}")
    
    # 时序划分
    split_idx = int(len(X) * 0.8)
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    logger.info(f"训练集: {len(X_train)}, 测试集: {len(X_test)}")
    
    # 训练
    model = GradientBoostingModel(n_estimators=100, learning_rate=0.05, max_depth=4)
    model.fit(X_train, y_train)
    
    # 评估
    y_prob = model.predict_proba(X_test)[:, 1]
    y_pred = (y_prob > 0.5).astype(int)
    
    accuracy = np.mean(y_pred == y_test)
    
    # 高置信度准确率
    high_conf_mask = np.abs(y_prob - 0.5) > 0.2
    if high_conf_mask.sum() > 0:
        high_conf_acc = np.mean(y_pred[high_conf_mask] == y_test[high_conf_mask])
    else:
        high_conf_acc = accuracy
    
    logger.info(f"\n{'='*60}")
    logger.info("评估结果")
    logger.info(f"{'='*60}")
    logger.info(f"总体准确率: {accuracy:.4f} ({accuracy*100:.2f}%)")
    logger.info(f"高置信度准确率: {high_conf_acc:.4f}")
    
    # 保存
    if save_path:
        model.save(save_path)
    
    return model, accuracy


def main():
    parser = argparse.ArgumentParser(description='训练高级模型')
    parser.add_argument('--data', type=str, default='sector_data_real.csv')
    args = parser.parse_args()
    
    logger.info("加载数据...")
    fetcher = DataFetcher()
    df = fetcher.load_data(args.data)
    
    if df.empty:
        logger.error("没有数据")
        return
    
    logger.info(f"加载数据: {len(df)} 条")
    
    # 训练
    model, accuracy = train_advanced(df, save_path=f"{MODELS_DIR}/model_advanced.pkl")
    
    logger.info(f"\n{'='*60}")
    logger.info("训练完成!")
    logger.info(f"{'='*60}")
    logger.info(f"最终准确率: {accuracy*100:.2f}%")


if __name__ == '__main__':
    main()
