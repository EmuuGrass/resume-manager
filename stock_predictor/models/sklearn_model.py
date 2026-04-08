"""
简化版预测模型 - 只使用 scikit-learn
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, TimeSeriesSplit
from sklearn.metrics import accuracy_score, roc_auc_score, classification_report
import joblib
import logging
from pathlib import Path

from config import MODELS_DIR, FEATURE_COLUMNS, CV_FOLDS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SklearnTrainer:
    """Scikit-Learn 训练器 (简化版)"""
    
    def __init__(self, model_type='rf'):
        """
        Args:
            model_type: 'rf'(随机森林), 'gbdt'(梯度提升), 'lr'(逻辑回归)
        """
        self.model_type = model_type
        self.model = None
        self.feature_importance = None
        
        if model_type == 'rf':
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            )
        elif model_type == 'gbdt':
            self.model = GradientBoostingClassifier(
                n_estimators=100,
                max_depth=5,
                learning_rate=0.1,
                random_state=42
            )
        elif model_type == 'lr':
            self.model = LogisticRegression(
                max_iter=1000,
                random_state=42
            )
        else:
            raise ValueError(f"Unknown model type: {model_type}")
    
    def prepare_data(self, df, feature_cols=None, target_col='target'):
        """准备数据"""
        if feature_cols is None:
            feature_cols = FEATURE_COLUMNS
        
        # 确保所有特征列存在
        available_cols = [c for c in feature_cols if c in df.columns]
        missing_cols = set(feature_cols) - set(available_cols)
        if missing_cols:
            logger.warning(f"缺失特征列: {missing_cols}")
        
        X = df[available_cols].copy()
        
        # 处理无穷大和NaN值
        X = X.replace([np.inf, -np.inf], np.nan)
        X = X.fillna(X.median())
        
        # 创建目标变量 (次日涨跌)
        if target_col not in df.columns:
            df[target_col] = (df.groupby('sector')['close'].shift(-1) > df['close']).astype(int)
        
        y = df[target_col].values
        
        # 删除NaN标签
        mask = ~np.isnan(y)
        X = X[mask]
        y = y[mask]
        
        logger.info(f"特征数: {X.shape[1]}, 样本数: {len(X)}")
        
        return X.values, y, available_cols
    
    def train(self, X_train, y_train, X_val=None, y_val=None):
        """训练模型"""
        logger.info(f"训练 {self.model_type} 模型...")
        
        self.model.fit(X_train, y_train)
        
        # 特征重要性
        if hasattr(self.model, 'feature_importances_'):
            self.feature_importance = self.model.feature_importances_
        
        return self.model
    
    def evaluate(self, X_test, y_test):
        """评估模型"""
        y_pred = self.model.predict(X_test)
        y_prob = self.model.predict_proba(X_test)[:, 1]
        
        acc = accuracy_score(y_test, y_pred)
        auc = roc_auc_score(y_test, y_prob)
        
        logger.info(f"\n=== {self.model_type.upper()} 评估结果 ===")
        logger.info(f"准确率: {acc:.4f}")
        logger.info(f"AUC: {auc:.4f}")
        
        return {'accuracy': acc, 'auc': auc, 'predictions': y_pred, 'probabilities': y_prob}
    
    def predict(self, X):
        """预测"""
        if self.model is None:
            raise ValueError("模型未训练")
        
        # 处理无穷大和NaN
        X = np.where(np.isfinite(X), X, 0)
        
        prob = self.model.predict_proba(X)
        return prob
    
    def save_model(self, path):
        """保存模型"""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({
            'model': self.model,
            'model_type': self.model_type,
            'feature_importance': self.feature_importance
        }, path)
        logger.info(f"模型已保存: {path}")
    
    def load_model(self, path):
        """加载模型"""
        data = joblib.load(path)
        self.model = data['model']
        self.model_type = data['model_type']
        self.feature_importance = data.get('feature_importance')
        logger.info(f"模型已加载: {path}")


class SimpleEnsemble:
    """简单集成"""
    
    def __init__(self):
        self.models = {}
        self.weights = {}
    
    def add_model(self, name, model, weight=1.0):
        """添加模型"""
        self.models[name] = model
        self.weights[name] = weight
    
    def predict(self, X):
        """集成预测"""
        predictions = []
        
        for name, model in self.models.items():
            prob = model.predict_proba(X)[:, 1]
            predictions.append(prob * self.weights[name])
        
        # 加权平均
        total_weight = sum(self.weights.values())
        ensemble_prob = sum(predictions) / total_weight
        
        return ensemble_prob
    
    def evaluate(self, X_test, y_test):
        """评估集成模型"""
        ensemble_prob = self.predict(X_test)
        ensemble_pred = (ensemble_prob > 0.5).astype(int)
        
        acc = accuracy_score(y_test, ensemble_pred)
        auc = roc_auc_score(y_test, ensemble_prob)
        
        logger.info(f"\n=== 集成模型评估 ===")
        logger.info(f"准确率: {acc:.4f}")
        logger.info(f"AUC: {auc:.4f}")
        
        return {'accuracy': acc, 'auc': auc}


if __name__ == '__main__':
    # 测试
    from features.technical import FeaturePipeline
    from data.fetcher import DataFetcher
    
    fetcher = DataFetcher()
    df = fetcher.load_data('sector_data.csv')
    
    if not df.empty:
        pipeline = FeaturePipeline()
        features_df = pipeline.process_all_sectors(df, save=False)
        
        if not features_df.empty:
            # 随机森林
            rf_trainer = SklearnTrainer('rf')
            X, y, feature_cols = rf_trainer.prepare_data(features_df)
            
            # 时序划分
            split_idx = int(len(X) * 0.8)
            X_train, X_test = X[:split_idx], X[split_idx:]
            y_train, y_test = y[:split_idx], y[split_idx:]
            
            rf_trainer.train(X_train, y_train)
            rf_trainer.evaluate(X_test, y_test)
            rf_trainer.save_model(f"{MODELS_DIR}/rf_model.pkl")
