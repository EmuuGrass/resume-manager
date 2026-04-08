#!/usr/bin/env python3
"""
增强版训练脚本 - 整合情绪因子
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
from features.sentiment import fetch_and_analyze, SECTOR_KEYWORDS

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class EnhancedModel:
    """增强版模型 - 整合技术和情绪特征"""
    
    def __init__(self, n_trees=20, max_depth=8):
        self.n_trees = n_trees
        self.max_depth = max_depth
        self.trees = []
        self.sentiment_weight = 0.3  # 情绪因子权重
    
    def _gini(self, y):
        """计算Gini不纯度"""
        if len(y) == 0:
            return 0
        p1 = np.mean(y)
        p0 = 1 - p1
        return 1 - p1**2 - p0**2
    
    def _split(self, X, y, feature_idx, threshold):
        """分割数据"""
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
        
        # 随机选择特征子集
        n_sample_features = max(1, int(np.sqrt(n_features)))
        feature_indices = np.random.choice(n_features, size=n_sample_features, replace=False)
        
        for feature_idx in feature_indices:
            # 使用分位数作为候选阈值
            feature_values = X[:, feature_idx]
            thresholds = np.percentile(feature_values, [20, 40, 60, 80])
            
            for threshold in thresholds:
                X_left, y_left, X_right, y_right = self._split(X, y, feature_idx, threshold)
                
                if len(y_left) < 5 or len(y_right) < 5:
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
        if depth >= self.max_depth or n_samples < 10 or len(np.unique(y)) == 1:
            return {'leaf': True, 'prediction': np.mean(y) > 0.5, 'depth': depth}
        
        feature, threshold, gain = self._best_split(X, y)
        
        if feature is None or gain < 0.001:
            return {'leaf': True, 'prediction': np.mean(y) > 0.5, 'depth': depth}
        
        X_left, y_left, X_right, y_right = self._split(X, y, feature, threshold)
        
        return {
            'leaf': False,
            'feature': feature,
            'threshold': threshold,
            'gain': gain,
            'depth': depth,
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
        logger.info(f"训练增强版模型 ({self.n_trees}棵树, 深度{self.max_depth})...")
        self.trees = []
        
        for i in range(self.n_trees):
            # Bootstrap采样
            indices = np.random.choice(len(X), size=len(X), replace=True)
            X_sample = X[indices]
            y_sample = y[indices]
            
            tree = self._build_tree(X_sample, y_sample)
            self.trees.append(tree)
            
            if (i + 1) % 5 == 0:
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
            pickle.dump({
                'trees': self.trees,
                'n_trees': self.n_trees,
                'max_depth': self.max_depth
            }, f)
        logger.info(f"模型已保存: {path}")
    
    def load(self, path):
        """加载模型"""
        import pickle
        with open(path, 'rb') as f:
            data = pickle.load(f)
            self.trees = data['trees']
            self.n_trees = data['n_trees']
            self.max_depth = data['max_depth']
        logger.info(f"模型已加载: {path}")


def merge_sentiment_features(features_df, sentiment_df):
    """合并技术和情绪特征"""
    if sentiment_df is None or sentiment_df.empty:
        logger.warning("情绪数据为空，使用技术特征训练")
        return features_df
    
    logger.info("合并情绪因子...")
    
    # 确保日期格式一致
    features_df['date'] = pd.to_datetime(features_df['date']).dt.date
    sentiment_df['date'] = pd.to_datetime(sentiment_df['date']).dt.date if 'date' in sentiment_df.columns else datetime.now().date()
    
    # 合并情绪分数
    # 简化处理：使用最新的情绪分数
    latest_sentiment = sentiment_df.groupby('sector')['sentiment_score'].last().reset_index()
    
    # 合并到特征数据
    features_df = features_df.merge(
        latest_sentiment,
        on='sector',
        how='left'
    )
    
    # 填充缺失值
    features_df['sentiment_score'] = features_df['sentiment_score'].fillna(0.5)
    
    # 添加情绪衍生特征
    features_df['sentiment_tech_interaction'] = features_df['sentiment_score'] * features_df['rsi'] / 50
    features_df['sentiment_momentum'] = features_df['sentiment_score'] * features_df['momentum_5d']
    
    logger.info(f"[OK] 合并完成，新增情绪特征")
    return features_df


def train_enhanced(features_df, sentiment_df=None, save_path=None):
    """训练增强版模型"""
    logger.info(f"\n{'='*60}")
    logger.info("训练增强版模型 (技术+情绪)")
    logger.info(f"{'='*60}")
    
    # 合并情绪因子
    if sentiment_df is not None:
        features_df = merge_sentiment_features(features_df, sentiment_df)
    
    # 准备特征
    base_features = [c for c in FEATURE_COLUMNS if c in features_df.columns]
    extra_features = ['sentiment_score', 'sentiment_tech_interaction', 'sentiment_momentum']
    available_extra = [c for c in extra_features if c in features_df.columns]
    
    feature_cols = base_features + available_extra
    
    logger.info(f"基础特征: {len(base_features)}个")
    logger.info(f"情绪特征: {len(available_extra)}个")
    logger.info(f"总特征数: {len(feature_cols)}个")
    
    # 准备数据
    X = features_df[feature_cols].values.astype(float)
    
    # 创建标签
    y = (features_df.groupby('sector')['close'].shift(-1) > features_df['close']).astype(int).values
    
    # 删除NaN
    mask = ~np.isnan(X).any(axis=1) & ~np.isnan(y)
    X = X[mask]
    y = y[mask]
    
    # 处理无穷大
    X = np.where(np.isfinite(X), X, 0)
    
    logger.info(f"总样本: {len(X)}")
    logger.info(f"涨跌分布: 涨={(y==1).sum()}, 跌={(y==0).sum()}")
    
    # 时序划分
    split_idx = int(len(X) * 0.8)
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    logger.info(f"训练集: {len(X_train)}, 测试集: {len(X_test)}")
    
    # 训练
    model = EnhancedModel(n_trees=20, max_depth=8)
    model.fit(X_train, y_train)
    
    # 评估
    y_prob = model.predict_proba(X_test)[:, 1]
    y_pred = (y_prob > 0.5).astype(int)
    
    accuracy = np.mean(y_pred == y_test)
    
    logger.info(f"\n{'='*60}")
    logger.info("评估结果")
    logger.info(f"{'='*60}")
    logger.info(f"准确率: {accuracy:.4f} ({accuracy*100:.2f}%)")
    
    # 计算不同阈值的准确率
    for threshold in [0.55, 0.6, 0.65]:
        high_conf = y_prob > threshold
        if high_conf.sum() > 0:
            acc = np.mean(y_pred[high_conf] == y_test[high_conf])
            logger.info(f"高置信度(>{threshold})准确率: {acc:.4f} (样本数: {high_conf.sum()})")
    
    # 保存模型
    if save_path:
        model.save(save_path)
    
    return model, accuracy


def main():
    parser = argparse.ArgumentParser(description='训练增强版模型')
    parser.add_argument('--data', type=str, default='sector_data_real.csv', help='数据文件')
    parser.add_argument('--sentiment', action='store_true', help='使用情绪因子')
    parser.add_argument('--skip-sentiment-fetch', action='store_true', help='跳过获取新闻')
    args = parser.parse_args()
    
    # 加载数据
    logger.info("加载数据...")
    fetcher = DataFetcher()
    df = fetcher.load_data(args.data)
    
    if df.empty:
        logger.error("没有数据")
        return
    
    logger.info(f"加载数据: {len(df)} 条")
    
    # 特征工程
    logger.info("计算技术特征...")
    pipeline = FeaturePipeline()
    features_df = pipeline.process_all_sectors(df, save=True)
    
    if features_df.empty:
        logger.error("特征计算失败")
        return
    
    logger.info(f"技术特征完成: {len(features_df)} 条")
    
    # 获取情绪数据
    sentiment_df = None
    if args.sentiment:
        if not args.skip_sentiment_fetch:
            sentiment_df = fetch_and_analyze()
        else:
            # 尝试加载已有情绪数据
            sentiment_path = DATA_DIR.parent / "sentiment" / "sector_sentiment.csv"
            if sentiment_path.exists():
                sentiment_df = pd.read_csv(sentiment_path, encoding='utf-8-sig')
                logger.info(f"加载已有情绪数据: {len(sentiment_df)} 条")
    
    # 训练
    model, accuracy = train_enhanced(
        features_df,
        sentiment_df=sentiment_df,
        save_path=f"{MODELS_DIR}/model_enhanced.pkl"
    )
    
    logger.info(f"\n{'='*60}")
    logger.info("训练完成!")
    logger.info(f"{'='*60}")
    logger.info(f"模型已保存: {MODELS_DIR}/model_enhanced.pkl")
    logger.info(f"最终准确率: {accuracy*100:.2f}%")


if __name__ == '__main__':
    main()
