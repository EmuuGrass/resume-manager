"""
XGBoost / LightGBM 预测模型
"""
import numpy as np
import pandas as pd
import xgboost as xgb
import lightgbm as lgb
from sklearn.model_selection import train_test_split, TimeSeriesSplit
from sklearn.metrics import accuracy_score, roc_auc_score, classification_report, confusion_matrix
import joblib
import logging
from pathlib import Path
import json

from config import XGB_CONFIG, LGB_CONFIG, MODELS_DIR, FEATURE_COLUMNS, CV_FOLDS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class XGBoostTrainer:
    """XGBoost训练器"""
    
    def __init__(self, config=None):
        self.config = config or XGB_CONFIG
        self.model = None
        self.feature_importance = None
    
    def prepare_data(self, df, feature_cols=None, target_col='target', test_size=0.2):
        """
        准备数据
        
        Args:
            df: DataFrame with features and target
            feature_cols: 特征列列表
            target_col: 目标列名
        """
        if feature_cols is None:
            feature_cols = FEATURE_COLUMNS
        
        # 确保所有特征列存在
        available_cols = [c for c in feature_cols if c in df.columns]
        missing_cols = set(feature_cols) - set(available_cols)
        if missing_cols:
            logger.warning(f"缺失特征列: {missing_cols}")
        
        X = df[available_cols].values
        
        # 创建目标变量 (次日涨跌)
        if target_col not in df.columns:
            df[target_col] = (df.groupby('sector')['close'].shift(-1) > df['close']).astype(int)
        
        y = df[target_col].values
        
        # 删除NaN值
        mask = ~np.isnan(X).any(axis=1) & ~np.isnan(y)
        X = X[mask]
        y = y[mask]
        
        # 时序划分 (避免数据泄露)
        split_idx = int(len(X) * (1 - test_size))
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        logger.info(f"训练集: {len(X_train)}, 测试集: {len(X_test)}")
        logger.info(f"特征数: {X.shape[1]}")
        
        return X_train, X_test, y_train, y_test, available_cols
    
    def train(self, X_train, y_train, X_val=None, y_val=None, use_cv=True):
        """训练模型"""
        
        if use_cv and X_val is None:
            # 时序交叉验证
            logger.info("使用时序交叉验证...")
            tscv = TimeSeriesSplit(n_splits=CV_FOLDS)
            
            cv_scores = []
            for fold, (train_idx, val_idx) in enumerate(tscv.split(X_train)):
                X_tr, X_va = X_train[train_idx], X_train[val_idx]
                y_tr, y_va = y_train[train_idx], y_train[val_idx]
                
                model = xgb.XGBClassifier(**self.config)
                model.fit(
                    X_tr, y_tr,
                    eval_set=[(X_va, y_va)],
                    verbose=False
                )
                
                y_pred = model.predict(X_va)
                acc = accuracy_score(y_va, y_pred)
                cv_scores.append(acc)
                logger.info(f"Fold {fold+1}: Acc={acc:.4f}")
            
            logger.info(f"CV平均准确率: {np.mean(cv_scores):.4f} (+/- {np.std(cv_scores):.4f})")
        
        # 在全部训练数据上训练最终模型
        logger.info("训练最终模型...")
        self.model = xgb.XGBClassifier(**self.config)
        
        eval_set = None
        if X_val is not None and y_val is not None:
            eval_set = [(X_val, y_val)]
        
        self.model.fit(
            X_train, y_train,
            eval_set=eval_set,
            verbose=True
        )
        
        # 特征重要性
        self.feature_importance = pd.DataFrame({
            'feature': range(X_train.shape[1]),
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        return self.model
    
    def evaluate(self, X_test, y_test):
        """评估模型"""
        y_pred = self.model.predict(X_test)
        y_prob = self.model.predict_proba(X_test)[:, 1]
        
        acc = accuracy_score(y_test, y_pred)
        auc = roc_auc_score(y_test, y_prob)
        
        logger.info(f"\n=== XGBoost 评估结果 ===")
        logger.info(f"准确率: {acc:.4f}")
        logger.info(f"AUC: {auc:.4f}")
        logger.info(f"\n分类报告:\n{classification_report(y_test, y_pred, target_names=['跌', '涨'])}")
        
        return {'accuracy': acc, 'auc': auc, 'predictions': y_pred, 'probabilities': y_prob}
    
    def predict(self, X):
        """预测"""
        if self.model is None:
            raise ValueError("模型未训练")
        
        prob = self.model.predict_proba(X)
        return prob
    
    def save_model(self, path):
        """保存模型"""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.model, path)
        
        # 保存配置
        config_path = Path(path).with_suffix('.config.json')
        with open(config_path, 'w') as f:
            json.dump(self.config, f, indent=2)
        
        logger.info(f"模型已保存: {path}")
    
    def load_model(self, path):
        """加载模型"""
        self.model = joblib.load(path)
        logger.info(f"模型已加载: {path}")


class LightGBMTrainer:
    """LightGBM训练器"""
    
    def __init__(self, config=None):
        self.config = config or LGB_CONFIG
        self.model = None
    
    def prepare_data(self, df, feature_cols=None, target_col='target'):
        """准备数据"""
        if feature_cols is None:
            feature_cols = FEATURE_COLUMNS
        
        available_cols = [c for c in feature_cols if c in df.columns]
        X = df[available_cols].values
        
        if target_col not in df.columns:
            df[target_col] = (df.groupby('sector')['close'].shift(-1) > df['close']).astype(int)
        
        y = df[target_col].values
        
        # 删除NaN
        mask = ~np.isnan(X).any(axis=1) & ~np.isnan(y)
        X = X[mask]
        y = y[mask]
        
        return X, y, available_cols
    
    def train(self, X_train, y_train, X_val=None, y_val=None):
        """训练模型"""
        
        train_data = lgb.Dataset(X_train, label=y_train)
        valid_data = None
        if X_val is not None and y_val is not None:
            valid_data = lgb.Dataset(X_val, label=y_val, reference=train_data)
        
        logger.info("训练 LightGBM...")
        
        self.model = lgb.train(
            self.config,
            train_data,
            num_boost_round=500,
            valid_sets=[valid_data] if valid_data else None,
            callbacks=[lgb.early_stopping(50), lgb.log_evaluation(period=50)]
        )
        
        return self.model
    
    def evaluate(self, X_test, y_test):
        """评估模型"""
        y_prob = self.model.predict(X_test)
        y_pred = (y_prob > 0.5).astype(int)
        
        acc = accuracy_score(y_test, y_pred)
        auc = roc_auc_score(y_test, y_prob)
        
        logger.info(f"\n=== LightGBM 评估结果 ===")
        logger.info(f"准确率: {acc:.4f}")
        logger.info(f"AUC: {auc:.4f}")
        
        return {'accuracy': acc, 'auc': auc, 'predictions': y_pred, 'probabilities': y_prob}
    
    def predict(self, X):
        """预测"""
        return self.model.predict(X)
    
    def save_model(self, path):
        """保存模型"""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.model.save_model(path)
        logger.info(f"模型已保存: {path}")
    
    def load_model(self, path):
        """加载模型"""
        self.model = lgb.Booster(model_file=path)
        logger.info(f"模型已加载: {path}")


class ModelEnsemble:
    """模型集成"""
    
    def __init__(self, models=None, weights=None):
        """
        Args:
            models: dict of {name: model}
            weights: dict of {name: weight}
        """
        self.models = models or {}
        self.weights = weights or {}
    
    def add_model(self, name, model, weight=1.0):
        """添加模型"""
        self.models[name] = model
        self.weights[name] = weight
    
    def predict(self, X, method='weighted'):
        """
        集成预测
        
        Args:
            X: 输入特征
            method: 'weighted'(加权平均), 'vote'(投票), 'stack'(堆叠)
        """
        predictions = {}
        
        for name, model in self.models.items():
            if hasattr(model, 'predict_proba'):
                prob = model.predict_proba(X)[:, 1]
            else:
                prob = model.predict(X)
            predictions[name] = prob
        
        if method == 'weighted':
            # 加权平均
            total_weight = sum(self.weights.values())
            ensemble_prob = sum(
                predictions[name] * self.weights[name] 
                for name in predictions
            ) / total_weight
            
        elif method == 'vote':
            # 硬投票
            votes = np.array([
                (predictions[name] > 0.5).astype(int) 
                for name in predictions
            ])
            ensemble_prob = np.mean(votes, axis=0)
            
        else:
            raise ValueError(f"Unknown method: {method}")
        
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
        
        # 各模型对比
        for name, model in self.models.items():
            if hasattr(model, 'predict_proba'):
                prob = model.predict_proba(X_test)[:, 1]
            else:
                prob = model.predict(X_test)
            pred = (prob > 0.5).astype(int)
            model_acc = accuracy_score(y_test, pred)
            logger.info(f"  {name}: {model_acc:.4f}")
        
        return {'accuracy': acc, 'auc': auc}


if __name__ == '__main__':
    # 测试模型
    from features.technical import FeaturePipeline
    from data.fetcher import DataFetcher
    
    fetcher = DataFetcher()
    df = fetcher.load_data('sector_data.parquet')
    
    if not df.empty:
        pipeline = FeaturePipeline()
        features_df = pipeline.process_all_sectors(df, save=False)
        
        if not features_df.empty:
            # XGBoost
            xgb_trainer = XGBoostTrainer()
            X_train, X_test, y_train, y_test, feature_cols = xgb_trainer.prepare_data(features_df)
            xgb_trainer.train(X_train, y_train)
            xgb_trainer.evaluate(X_test, y_test)
            xgb_trainer.save_model(f"{MODELS_DIR}/xgboost.pkl")
            
            # LightGBM
            lgb_trainer = LightGBMTrainer()
            X, y, _ = lgb_trainer.prepare_data(features_df)
            split_idx = int(len(X) * 0.8)
            X_tr, X_te = X[:split_idx], X[split_idx:]
            y_tr, y_te = y[:split_idx], y[split_idx:]
            lgb_trainer.train(X_tr, y_tr, X_te, y_te)
            lgb_trainer.evaluate(X_te, y_te)
            lgb_trainer.save_model(f"{MODELS_DIR}/lightgbm.txt")
