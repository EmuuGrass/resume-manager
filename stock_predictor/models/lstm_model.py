"""
LSTM 时序预测模型
"""
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import logging
from pathlib import Path
import json

from config import LSTM_CONFIG, MODELS_DIR, LOOKBACK_WINDOW, FEATURE_COLUMNS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 设置随机种子
torch.manual_seed(42)
np.random.seed(42)


class SectorDataset(Dataset):
    """板块数据集"""
    
    def __init__(self, X, y):
        self.X = torch.FloatTensor(X)
        self.y = torch.LongTensor(y)
    
    def __len__(self):
        return len(self.X)
    
    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]


class LSTMPredictor(nn.Module):
    """LSTM预测模型"""
    
    def __init__(self, input_size, hidden_size, num_layers, dropout=0.3, num_classes=2):
        super(LSTMPredictor, self).__init__()
        
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        # LSTM层
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0
        )
        
        # Attention机制
        self.attention = nn.Sequential(
            nn.Linear(hidden_size, hidden_size // 2),
            nn.Tanh(),
            nn.Linear(hidden_size // 2, 1),
            nn.Softmax(dim=1)
        )
        
        # 全连接层
        self.fc = nn.Sequential(
            nn.Linear(hidden_size, hidden_size // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_size // 2, num_classes)
        )
    
    def forward(self, x):
        # x: (batch, seq_len, features)
        
        # LSTM输出
        lstm_out, (hidden, cell) = self.lstm(x)  # lstm_out: (batch, seq_len, hidden)
        
        # Attention权重
        attn_weights = self.attention(lstm_out)  # (batch, seq_len, 1)
        
        # 加权求和
        context = torch.sum(attn_weights * lstm_out, dim=1)  # (batch, hidden)
        
        # 全连接分类
        output = self.fc(context)  # (batch, num_classes)
        
        return output
    
    def predict_proba(self, x):
        """预测概率"""
        self.eval()
        with torch.no_grad():
            logits = self.forward(x)
            probs = torch.softmax(logits, dim=1)
        return probs


class LSTMTrainer:
    """LSTM训练器"""
    
    def __init__(self, config=None):
        self.config = config or LSTM_CONFIG
        self.model = None
        self.scaler = StandardScaler()
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"使用设备: {self.device}")
    
    def prepare_data(self, X, y, test_size=0.2, val_size=0.1):
        """
        准备数据集
        
        Args:
            X: 特征序列 (samples, timesteps, features)
            y: 标签 (samples,)
        """
        # 数据标准化 (对每个特征分别标准化)
        n_samples, n_timesteps, n_features = X.shape
        X_reshaped = X.reshape(-1, n_features)
        X_scaled = self.scaler.fit_transform(X_reshaped)
        X_scaled = X_scaled.reshape(n_samples, n_timesteps, n_features)
        
        # 划分训练/验证/测试集
        X_temp, X_test, y_temp, y_test = train_test_split(
            X_scaled, y, test_size=test_size, random_state=42, stratify=y
        )
        
        val_ratio = val_size / (1 - test_size)
        X_train, X_val, y_train, y_val = train_test_split(
            X_temp, y_temp, test_size=val_ratio, random_state=42, stratify=y_temp
        )
        
        # 创建DataLoader
        train_dataset = SectorDataset(X_train, y_train)
        val_dataset = SectorDataset(X_val, y_val)
        test_dataset = SectorDataset(X_test, y_test)
        
        train_loader = DataLoader(
            train_dataset, batch_size=self.config['batch_size'], shuffle=True
        )
        val_loader = DataLoader(
            val_dataset, batch_size=self.config['batch_size'], shuffle=False
        )
        test_loader = DataLoader(
            test_dataset, batch_size=self.config['batch_size'], shuffle=False
        )
        
        logger.info(f"训练集: {len(train_dataset)}, 验证集: {len(val_dataset)}, 测试集: {len(test_dataset)}")
        
        return train_loader, val_loader, test_loader
    
    def build_model(self, input_size):
        """构建模型"""
        self.model = LSTMPredictor(
            input_size=input_size,
            hidden_size=self.config['hidden_size'],
            num_layers=self.config['num_layers'],
            dropout=self.config['dropout']
        ).to(self.device)
        
        logger.info(f"模型参数: {sum(p.numel() for p in self.model.parameters())}")
        
        return self.model
    
    def train(self, train_loader, val_loader, save_path=None):
        """训练模型"""
        
        criterion = nn.CrossEntropyLoss()
        optimizer = torch.optim.Adam(
            self.model.parameters(), 
            lr=self.config['learning_rate'],
            weight_decay=1e-5
        )
        
        scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
            optimizer, mode='max', factor=0.5, patience=5, verbose=True
        )
        
        best_val_acc = 0
        patience_counter = 0
        
        history = {
            'train_loss': [],
            'train_acc': [],
            'val_loss': [],
            'val_acc': []
        }
        
        for epoch in range(self.config['epochs']):
            # 训练
            self.model.train()
            train_loss = 0
            train_correct = 0
            train_total = 0
            
            for X_batch, y_batch in train_loader:
                X_batch = X_batch.to(self.device)
                y_batch = y_batch.to(self.device)
                
                optimizer.zero_grad()
                outputs = self.model(X_batch)
                loss = criterion(outputs, y_batch)
                loss.backward()
                
                # 梯度裁剪
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
                
                optimizer.step()
                
                train_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                train_total += y_batch.size(0)
                train_correct += (predicted == y_batch).sum().item()
            
            train_loss /= len(train_loader)
            train_acc = train_correct / train_total
            
            # 验证
            val_loss, val_acc = self.evaluate(val_loader)
            
            history['train_loss'].append(train_loss)
            history['train_acc'].append(train_acc)
            history['val_loss'].append(val_loss)
            history['val_acc'].append(val_acc)
            
            logger.info(f"Epoch {epoch+1}/{self.config['epochs']} - "
                       f"Train Loss: {train_loss:.4f}, Acc: {train_acc:.4f} | "
                       f"Val Loss: {val_loss:.4f}, Acc: {val_acc:.4f}")
            
            # 学习率调整
            scheduler.step(val_acc)
            
            # 早停
            if val_acc > best_val_acc:
                best_val_acc = val_acc
                patience_counter = 0
                
                # 保存最佳模型
                if save_path:
                    self.save_model(save_path)
            else:
                patience_counter += 1
                
            if patience_counter >= self.config['early_stopping_patience']:
                logger.info(f"早停触发，最佳验证准确率: {best_val_acc:.4f}")
                break
        
        return history
    
    def evaluate(self, data_loader):
        """评估模型"""
        self.model.eval()
        criterion = nn.CrossEntropyLoss()
        
        total_loss = 0
        correct = 0
        total = 0
        
        with torch.no_grad():
            for X_batch, y_batch in data_loader:
                X_batch = X_batch.to(self.device)
                y_batch = y_batch.to(self.device)
                
                outputs = self.model(X_batch)
                loss = criterion(outputs, y_batch)
                
                total_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                total += y_batch.size(0)
                correct += (predicted == y_batch).sum().item()
        
        avg_loss = total_loss / len(data_loader)
        accuracy = correct / total
        
        return avg_loss, accuracy
    
    def predict(self, X):
        """预测"""
        self.model.eval()
        
        # 标准化
        n_samples, n_timesteps, n_features = X.shape
        X_reshaped = X.reshape(-1, n_features)
        X_scaled = self.scaler.transform(X_reshaped)
        X_scaled = X_scaled.reshape(n_samples, n_timesteps, n_features)
        
        X_tensor = torch.FloatTensor(X_scaled).to(self.device)
        
        with torch.no_grad():
            probs = self.model.predict_proba(X_tensor)
        
        return probs.cpu().numpy()
    
    def save_model(self, path):
        """保存模型"""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        
        checkpoint = {
            'model_state_dict': self.model.state_dict(),
            'scaler': self.scaler,
            'config': self.config
        }
        torch.save(checkpoint, path)
        logger.info(f"模型已保存: {path}")
    
    def load_model(self, path):
        """加载模型"""
        checkpoint = torch.load(path, map_location=self.device)
        
        self.config = checkpoint.get('config', LSTM_CONFIG)
        self.scaler = checkpoint['scaler']
        
        # 重建模型
        input_size = self.scaler.mean_.shape[0]
        self.build_model(input_size)
        
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model.to(self.device)
        
        logger.info(f"模型已加载: {path}")


if __name__ == '__main__':
    # 测试模型
    from features.technical import FeaturePipeline
    from data.fetcher import DataFetcher
    
    # 加载数据
    fetcher = DataFetcher()
    df = fetcher.load_data('sector_data.parquet')
    
    if not df.empty:
        # 计算特征
        pipeline = FeaturePipeline()
        features_df = pipeline.process_all_sectors(df, save=False)
        
        if not features_df.empty:
            # 创建序列
            X, y, info = pipeline.create_sequences(features_df)
            
            logger.info(f"数据形状: X={X.shape}, y={y.shape}")
            logger.info(f"涨跌分布: 涨={(y==1).sum()}, 跌={(y==0).sum()}")
            
            # 训练
            trainer = LSTMTrainer()
            train_loader, val_loader, test_loader = trainer.prepare_data(X, y)
            
            trainer.build_model(input_size=X.shape[2])
            history = trainer.train(train_loader, val_loader, 
                                   save_path=f"{MODELS_DIR}/lstm_best.pt")
            
            # 测试集评估
            test_loss, test_acc = trainer.evaluate(test_loader)
            logger.info(f"测试集准确率: {test_acc:.4f}")
