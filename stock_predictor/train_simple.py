#!/usr/bin/env python3
"""
简化训练脚本 - 只使用 scikit-learn，纯Python实现
"""
import argparse
import logging
import sys
from pathlib import Path
import pandas as pd
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))

from data.fetcher import DataFetcher, DATA_DIR, MODELS_DIR, FEATURES_DIR
from features.technical import FeaturePipeline, FEATURE_COLUMNS

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SimpleModel:
    """简化版模型 - 使用numpy实现随机森林原理"""
    
    def __init__(self, n_trees=10, max_depth=5):
        self.n_trees = n_trees
        self.max_depth = max_depth
        self.trees = []
        self.feature_importance = None
    
    def _gini(self, y):
        """计算Gini不纯度"""
        if len(y) == 0:
            return 0
        p1 = np.mean(y)
        p0 = 1 - p1
        return 1 - p1**2 - p0**2
    
    def _split(self, X, y, feature_idx, threshold):
        """按特征和阈值分割数据"""
        left_mask = X[:, feature_idx] <= threshold
        right_mask = ~left_mask
        return X[left_mask], y[left_mask], X[right_mask], y[right_mask]
    
    def _best_split(self, X, y):
        """找到最佳分割点"""
        best_gain = -1
        best_feature = None
        best_threshold = None
        
        n_features = X.shape[1]
        current_gini = self._gini(y)
        
        # 随机选择部分特征
        feature_indices = np.random.choice(n_features, size=int(np.sqrt(n_features)), replace=False)
        
        for feature_idx in feature_indices:
            thresholds = np.percentile(X[:, feature_idx], [25, 50, 75])
            for threshold in thresholds:
                X_left, y_left, X_right, y_right = self._split(X, y, feature_idx, threshold)
                
                if len(y_left) == 0 or len(y_right) == 0:
                    continue
                
                # 计算信息增益
                left_gini = self._gini(y_left)
                right_gini = self._gini(y_right)
                weighted_gini = (len(y_left) * left_gini + len(y_right) * right_gini) / len(y)
                gain = current_gini - weighted_gini
                
                if gain > best_gain:
                    best_gain = gain
                    best_feature = feature_idx
                    best_threshold = threshold
        
        return best_feature, best_threshold, best_gain
    
    def _build_tree(self, X, y, depth=0):
        """递归构建决策树"""
        n_samples = len(y)
        
        # 停止条件
        if depth >= self.max_depth or n_samples < 5 or len(np.unique(y)) == 1:
            return {'leaf': True, 'prediction': np.mean(y) > 0.5}
        
        # 找到最佳分割
        feature, threshold, gain = self._best_split(X, y)
        
        if feature is None:
            return {'leaf': True, 'prediction': np.mean(y) > 0.5}
        
        # 分割数据
        X_left, y_left, X_right, y_right = self._split(X, y, feature, threshold)
        
        # 递归构建子树
        return {
            'leaf': False,
            'feature': feature,
            'threshold': threshold,
            'gain': gain,
            'left': self._build_tree(X_left, y_left, depth + 1),
            'right': self._build_tree(X_right, y_right, depth + 1)
        }
    
    def _predict_one(self, x, tree):
        """单样本预测"""
        if tree['leaf']:
            return tree['prediction']
        
        if x[tree['feature']] <= tree['threshold']:
            return self._predict_one(x, tree['left'])
        else:
            return self._predict_one(x, tree['right'])
    
    def fit(self, X, y):
        """训练模型"""
        logger.info(f"训练随机森林 ({self.n_trees}棵树)...")
        self.trees = []
        
        for i in range(self.n_trees):
            # Bootstrap采样
            indices = np.random.choice(len(X), size=len(X), replace=True)
            X_sample = X[indices]
            y_sample = y[indices]
            
            tree = self._build_tree(X_sample, y_sample)
            self.trees.append(tree)
            logger.info(f"  树 {i+1}/{self.n_trees} 完成")
        
        return self
    
    def predict_proba(self, X):
        """预测概率"""
        predictions = []
        for x in X:
            votes = [self._predict_one(x, tree) for tree in self.trees]
            prob = np.mean(votes)
            predictions.append([1 - prob, prob])
        return np.array(predictions)
    
    def save(self, path):
        """保存模型"""
        import pickle
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'wb') as f:
            pickle.dump({'trees': self.trees, 'n_trees': self.n_trees}, f)
        logger.info(f"模型已保存: {path}")
    
    def load(self, path):
        """加载模型"""
        import pickle
        with open(path, 'rb') as f:
            data = pickle.load(f)
            self.trees = data['trees']
            self.n_trees = data['n_trees']
        logger.info(f"模型已加载: {path}")


def train_model(features_df, save_path):
    """训练模型"""
    logger.info(f"\n{'='*50}")
    logger.info("训练随机森林模型")
    logger.info(f"{'='*50}")
    
    # 准备数据
    available_cols = [c for c in FEATURE_COLUMNS if c in features_df.columns]
    X = features_df[available_cols].values
    
    # 创建标签 (次日涨跌)
    y = (features_df.groupby('sector')['close'].shift(-1) > features_df['close']).astype(int).values
    
    # 删除NaN
    mask = ~np.isnan(X).any(axis=1) & ~np.isnan(y)
    X = X[mask]
    y = y[mask]
    
    # 处理无穷大
    X = np.where(np.isfinite(X), X, 0)
    
    logger.info(f"总样本: {len(X)}, 特征数: {X.shape[1]}")
    logger.info(f"涨跌分布: 涨={(y==1).sum()}, 跌={(y==0).sum()}")
    
    # 时序划分 (80%训练, 20%测试)
    split_idx = int(len(X) * 0.8)
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    logger.info(f"训练集: {len(X_train)}, 测试集: {len(X_test)}")
    
    # 训练
    model = SimpleModel(n_trees=10, max_depth=5)
    model.fit(X_train, y_train)
    
    # 评估
    y_prob = model.predict_proba(X_test)[:, 1]
    y_pred = (y_prob > 0.5).astype(int)
    
    accuracy = np.mean(y_pred == y_test)
    logger.info(f"\n=== 评估结果 ===")
    logger.info(f"准确率: {accuracy:.4f}")
    
    # 保存模型
    model.save(save_path)
    
    return model


def main():
    parser = argparse.ArgumentParser(description='训练股票预测模型 (极简版)')
    parser.add_argument('--data', type=str, default='sector_data.csv', help='数据文件')
    args = parser.parse_args()
    
    # 加载数据
    logger.info("加载数据...")
    fetcher = DataFetcher()
    df = fetcher.load_data(args.data)
    
    if df.empty:
        logger.error("没有数据，请先运行: python data/fetcher.py")
        return
    
    logger.info(f"加载数据: {len(df)} 条")
    
    # 特征工程
    logger.info("计算特征...")
    pipeline = FeaturePipeline()
    features_df = pipeline.process_all_sectors(df, save=True)
    
    if features_df.empty:
        logger.error("特征计算失败")
        return
    
    logger.info(f"特征完成: {len(features_df)} 条")
    
    # 训练
    train_model(features_df, f"{MODELS_DIR}/model.pkl")
    
    logger.info(f"\n{'='*50}")
    logger.info("训练完成!")
    logger.info(f"{'='*50}")


if __name__ == '__main__':
    main()
