"""
数据采集模块 - 只使用CSV格式
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 项目配置
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)
FEATURES_DIR = PROJECT_ROOT / "data" / "features"
FEATURES_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR = PROJECT_ROOT / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# 板块配置 (28个板块)
SECTORS = {
    '半导体': 'TECH001',
    '芯片概念': 'TECH002',
    '人工智能': 'TECH003',
    '国产软件': 'TECH004',
    '通信设备': 'TECH005',
    '白酒': 'CONS001',
    '食品饮料': 'CONS002',
    '家电行业': 'CONS003',
    '医药制造': 'CONS004',
    '医疗器械': 'CONS005',
    '煤炭行业': 'CYCL001',
    '钢铁行业': 'CYCL002',
    '有色金属': 'CYCL003',
    '化工行业': 'CYCL004',
    '水泥建材': 'CYCL005',
    '银行': 'FIN001',
    '保险': 'FIN002',
    '券商概念': 'FIN003',
    '房地产开发': 'FIN004',
    '光伏设备': 'ENE001',
    '电池': 'ENE002',
    '储能': 'ENE003',
    '风电设备': 'ENE004',
    '新能源汽车': 'ENE005',
    '汽车整车': 'MANU001',
    '专用设备': 'MANU002',
    '航天航空': 'MANU003',
    '电子元件': 'MANU004',
}


class DataGenerator:
    """模拟数据生成器"""
    
    @staticmethod
    def generate_sector_data(sector_name, start_date, end_date, trend_bias=0, volatility=0.02, seed=None):
        """生成单个板块的模拟K线数据"""
        if seed is not None:
            np.random.seed(seed)
        
        # 生成交易日 (排除周末)
        dates = pd.date_range(start=start_date, end=end_date, freq='B')
        n_days = len(dates)
        
        # 生成收益率序列
        returns = np.random.normal(trend_bias/252, volatility, n_days)
        for i in range(1, len(returns)):
            returns[i] += returns[i-1] * 0.1
        
        # 生成价格序列
        initial_price = 1000 + np.random.randint(-200, 200)
        prices = initial_price * np.exp(np.cumsum(returns))
        
        # 生成OHLCV
        df = pd.DataFrame({'date': dates, 'sector': sector_name})
        df['close'] = prices
        df['open'] = df['close'] * (1 + np.random.normal(0, 0.005, n_days))
        df['high'] = df[['open', 'close']].max(axis=1) * (1 + np.random.uniform(0, 0.01, n_days))
        df['low'] = df[['open', 'close']].min(axis=1) * (1 - np.random.uniform(0, 0.01, n_days))
        
        base_volume = 1000000
        df['volume'] = (base_volume * (1 + np.abs(returns) * 10) * np.random.uniform(0.5, 2, n_days)).astype(int)
        df['amount'] = df['close'] * df['volume']
        df['pct_change'] = df['close'].pct_change() * 100
        
        return df
    
    @staticmethod
    def generate_all_sectors(start_date, end_date):
        """生成所有板块的模拟数据"""
        logger.info(f"[模拟数据] 生成 {len(SECTORS)} 个板块数据")
        
        all_data = []
        sector_groups = {
            '科技': ['半导体', '芯片概念', '人工智能', '国产软件', '通信设备'],
            '消费': ['白酒', '食品饮料', '家电行业', '医药制造', '医疗器械'],
            '周期': ['煤炭行业', '钢铁行业', '有色金属', '化工行业', '水泥建材'],
            '金融': ['银行', '保险', '券商概念', '房地产开发'],
            '新能源': ['光伏设备', '电池', '储能', '风电设备', '新能源汽车'],
            '制造': ['汽车整车', '专用设备', '航天航空', '电子元件'],
        }
        
        group_trends = {k: np.random.uniform(-0.05, 0.05) for k in sector_groups.keys()}
        
        for sector_name in SECTORS.keys():
            group = None
            for g_name, sectors in sector_groups.items():
                if sector_name in sectors:
                    group = g_name
                    break
            
            trend = group_trends.get(group, 0) + np.random.uniform(-0.02, 0.02)
            
            df = DataGenerator.generate_sector_data(
                sector_name, start_date, end_date, 
                trend_bias=trend, volatility=0.025,
                seed=hash(sector_name) % 10000
            )
            all_data.append(df)
            logger.info(f"[OK] {sector_name}: {len(df)} 条")
        
        combined = pd.concat(all_data, ignore_index=True)
        
        # 添加市场效应
        dates = combined['date'].unique()
        for date in dates:
            if np.random.random() < 0.1:
                shock = np.random.normal(0, 0.02)
                mask = combined['date'] == date
                combined.loc[mask, 'close'] *= (1 + shock)
                combined.loc[mask, 'open'] *= (1 + shock)
                combined.loc[mask, 'high'] *= (1 + shock)
                combined.loc[mask, 'low'] *= (1 + shock)
        
        logger.info(f"[OK] 总共生成 {len(combined)} 条记录")
        return combined


class DataFetcher:
    """数据获取器"""
    
    def __init__(self, use_mock=True):
        self.data_dir = DATA_DIR
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.use_mock = use_mock
        self.generator = DataGenerator()
    
    def download_all_data(self, start_date=None, end_date=None):
        """下载/生成所有历史数据"""
        if start_date is None:
            start_date = (datetime.now() - timedelta(days=730)).strftime('%Y%m%d')
        if end_date is None:
            end_date = datetime.now().strftime('%Y%m%d')
        
        start = datetime.strptime(start_date, '%Y%m%d')
        end = datetime.strptime(end_date, '%Y%m%d')
        
        df = self.generator.generate_all_sectors(start, end)
        self.save_data(df, 'sector_data.csv')
        return df
    
    def save_data(self, df, filename='sector_data.csv'):
        """保存数据到CSV"""
        filepath = self.data_dir / filename
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"[OK] 数据已保存: {filepath}")
        
        # 数据统计
        stats = df.groupby('sector').agg({'date': ['min', 'max', 'count']}).reset_index()
        stats.columns = ['sector', 'start_date', 'end_date', 'records']
        stats.to_csv(self.data_dir / 'data_stats.csv', index=False, encoding='utf-8-sig')
        
    def load_data(self, filename='sector_data.csv'):
        """从CSV加载数据"""
        filepath = self.data_dir / filename
        if filepath.exists():
            df = pd.read_csv(filepath, encoding='utf-8-sig')
            df['date'] = pd.to_datetime(df['date'])
            logger.info(f"[OK] 数据已加载: {filepath} ({len(df)} 条)")
            return df
        else:
            logger.warning(f"[WARN] 文件不存在: {filepath}")
            return pd.DataFrame()


if __name__ == '__main__':
    fetcher = DataFetcher()
    end_date = datetime.now().strftime('%Y%m%d')
    start_date = (datetime.now() - timedelta(days=730)).strftime('%Y%m%d')
    
    print(f"\n{'='*60}")
    print("股票板块数据下载 (模拟模式)")
    print(f"{'='*60}")
    
    df = fetcher.download_all_data(start_date=start_date, end_date=end_date)
    
    if len(df) > 0:
        print(f"\n[OK] 下载成功!")
        print(f"总记录数: {len(df)}")
        print(f"板块数: {df['sector'].nunique()}")
        print(f"日期范围: {df['date'].min()} 至 {df['date'].max()}")
        print(f"\n数据预览:")
        print(df.head().to_string())
