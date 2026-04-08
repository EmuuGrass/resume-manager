"""
技术指标特征 - 纯pandas实现 (无需talib)
"""
import pandas as pd
import numpy as np
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 项目路径
PROJECT_ROOT = Path(__file__).parent.parent
FEATURES_DIR = PROJECT_ROOT / "data" / "features"
FEATURES_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR = PROJECT_ROOT / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# 特征列列表
FEATURE_COLUMNS = [
    'returns_1d', 'returns_5d', 'returns_20d',
    'returns_std_5d', 'returns_std_20d',
    'ma5', 'ma10', 'ma20', 'ma60',
    'ma5_diff', 'ma10_diff', 'ma20_diff',
    'rsi', 'rsi_change',
    'macd', 'macd_signal', 'macd_hist',
    'volume_ma5', 'volume_ratio',
    'volatility_5d', 'volatility_20d',
    'momentum_5d', 'momentum_20d',
]

# 技术指标参数
TECHNICAL_PARAMS = {
    'ma_windows': [5, 10, 20, 60],
    'rsi_period': 14,
    'macd_fast': 12,
    'macd_slow': 26,
    'macd_signal': 9,
}

# 回测配置
BACKTEST_CONFIG = {
    'initial_capital': 1000000,
    'commission_rate': 0.0003,
    'slippage': 0.001,
    'max_positions': 3,
    'position_size': 0.3,
    'stop_loss': 0.05,
    'take_profit': 0.10,
}

# 板块配置
SECTORS = {
    '半导体': 'TECH001', '芯片概念': 'TECH002', '人工智能': 'TECH003',
    '国产软件': 'TECH004', '通信设备': 'TECH005',
    '白酒': 'CONS001', '食品饮料': 'CONS002', '家电行业': 'CONS003',
    '医药制造': 'CONS004', '医疗器械': 'CONS005',
    '煤炭行业': 'CYCL001', '钢铁行业': 'CYCL002', '有色金属': 'CYCL003',
    '化工行业': 'CYCL004', '水泥建材': 'CYCL005',
    '银行': 'FIN001', '保险': 'FIN002', '券商概念': 'FIN003', '房地产开发': 'FIN004',
    '光伏设备': 'ENE001', '电池': 'ENE002', '储能': 'ENE003',
    '风电设备': 'ENE004', '新能源汽车': 'ENE005',
    '汽车整车': 'MANU001', '专用设备': 'MANU002', '航天航空': 'MANU003', '电子元件': 'MANU004',
}


class TechnicalFeatures:
    """技术指标特征 (纯pandas实现)"""
    
    def __init__(self):
        self.params = TECHNICAL_PARAMS
    
    def calculate_all(self, df):
        """计算所有技术指标"""
        df = df.copy()
        df = self._calculate_returns(df)
        df = self._calculate_ma(df)
        df = self._calculate_rsi(df)
        df = self._calculate_macd(df)
        df = self._calculate_volume_features(df)
        df = self._calculate_momentum(df)
        df = self._calculate_volatility(df)
        return df
    
    def _calculate_returns(self, df):
        """计算收益率"""
        close = df['close']
        df['returns_1d'] = close.pct_change()
        df['returns_5d'] = close.pct_change(5)
        df['returns_20d'] = close.pct_change(20)
        df['returns_std_5d'] = df['returns_1d'].rolling(5).std()
        df['returns_std_20d'] = df['returns_1d'].rolling(20).std()
        return df
    
    def _calculate_ma(self, df):
        """计算均线"""
        close = df['close']
        for window in self.params['ma_windows']:
            df[f'ma{window}'] = close.rolling(window=window).mean()
            df[f'ma{window}_diff'] = (close - df[f'ma{window}']) / df[f'ma{window}']
        return df
    
    def _calculate_rsi(self, df):
        """计算RSI"""
        close = df['close']
        delta = close.diff()
        gain = delta.where(delta > 0, 0).rolling(window=self.params['rsi_period']).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.params['rsi_period']).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        df['rsi_change'] = df['rsi'].diff()
        return df
    
    def _calculate_macd(self, df):
        """计算MACD"""
        close = df['close']
        exp1 = close.ewm(span=self.params['macd_fast'], adjust=False).mean()
        exp2 = close.ewm(span=self.params['macd_slow'], adjust=False).mean()
        df['macd'] = exp1 - exp2
        df['macd_signal'] = df['macd'].ewm(span=self.params['macd_signal'], adjust=False).mean()
        df['macd_hist'] = df['macd'] - df['macd_signal']
        return df
    
    def _calculate_volume_features(self, df):
        """计算量能特征"""
        df['volume_ma5'] = df['volume'].rolling(window=5).mean()
        df['volume_ratio'] = df['volume'] / df['volume_ma5']
        return df
    
    def _calculate_momentum(self, df):
        """计算动量"""
        close = df['close']
        df['momentum_5d'] = (close - close.shift(5)) / close.shift(5)
        df['momentum_20d'] = (close - close.shift(20)) / close.shift(20)
        return df
    
    def _calculate_volatility(self, df):
        """计算波动率"""
        returns = df['returns_1d']
        df['volatility_5d'] = returns.rolling(window=5).std() * np.sqrt(252)
        df['volatility_20d'] = returns.rolling(window=20).std() * np.sqrt(252)
        return df


class FeaturePipeline:
    """特征处理流水线"""
    
    def __init__(self):
        self.tech = TechnicalFeatures()
    
    def process_sector(self, df):
        """处理单个板块"""
        df = df.sort_values('date').reset_index(drop=True)
        df = self.tech.calculate_all(df)
        df = df.dropna()
        return df
    
    def process_all_sectors(self, df, save=True):
        """处理所有板块"""
        logger.info("开始计算特征...")
        results = []
        
        for sector in df['sector'].unique():
            sector_df = df[df['sector'] == sector].copy()
            try:
                sector_df = self.process_sector(sector_df)
                results.append(sector_df)
                logger.info(f"{sector}: {len(sector_df)} 条")
            except Exception as e:
                logger.error(f"{sector} 失败: {e}")
        
        if results:
            combined = pd.concat(results, ignore_index=True)
            if save:
                csv_path = FEATURES_DIR / 'features.csv'
                combined.to_csv(csv_path, index=False, encoding='utf-8-sig')
                logger.info(f"特征已保存: {csv_path}")
            return combined
        return pd.DataFrame()


if __name__ == '__main__':
    from data.fetcher import DataFetcher
    fetcher = DataFetcher()
    df = fetcher.load_data('sector_data.csv')
    
    if not df.empty:
        pipeline = FeaturePipeline()
        features_df = pipeline.process_all_sectors(df)
        print(f"\n特征数据: {len(features_df)} 条")
        print(f"特征列: {features_df.columns.tolist()}")
