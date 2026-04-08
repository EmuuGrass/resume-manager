"""
回测框架
"""
import pandas as pd
import numpy as np
from datetime import datetime
from dataclasses import dataclass
from typing import List, Dict, Optional
import logging
from pathlib import Path

from config import BACKTEST_CONFIG

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Trade:
    """交易记录"""
    date: datetime
    sector: str
    action: str  # 'buy', 'sell'
    price: float
    shares: float
    value: float
    commission: float


@dataclass
class Position:
    """持仓记录"""
    sector: str
    shares: float
    avg_cost: float
    current_price: float
    market_value: float
    unrealized_pnl: float
    realized_pnl: float = 0


class Backtester:
    """回测引擎"""
    
    def __init__(self, config=None):
        self.config = config or BACKTEST_CONFIG
        self.initial_capital = self.config['initial_capital']
        self.commission_rate = self.config['commission_rate']
        self.slippage = self.config['slippage']
        self.max_positions = self.config['max_positions']
        self.position_size = self.config['position_size']
        self.stop_loss = self.config['stop_loss']
        self.take_profit = self.config['take_profit']
        
        # 状态
        self.cash = self.initial_capital
        self.positions: Dict[str, Position] = {}
        self.trades: List[Trade] = []
        self.daily_nav: List[Dict] = []
        self.current_date = None
    
    def reset(self):
        """重置回测状态"""
        self.cash = self.initial_capital
        self.positions = {}
        self.trades = []
        self.daily_nav = []
        self.current_date = None
    
    def get_portfolio_value(self):
        """获取组合市值"""
        positions_value = sum(p.market_value for p in self.positions.values())
        return self.cash + positions_value
    
    def get_nav(self):
        """获取净值"""
        return self.get_portfolio_value() / self.initial_capital
    
    def buy(self, sector: str, price: float, date: datetime, 
            position_pct: float = None) -> bool:
        """
        买入
        
        Args:
            sector: 板块名称
            price: 买入价格
            date: 日期
            position_pct: 仓位比例 (默认使用config中的position_size)
        """
        if position_pct is None:
            position_pct = self.position_size
        
        # 检查是否已有持仓
        if sector in self.positions:
            return False
        
        # 检查持仓数量限制
        if len(self.positions) >= self.max_positions:
            return False
        
        # 计算买入金额 (考虑滑点)
        execution_price = price * (1 + self.slippage)
        invest_amount = self.get_portfolio_value() * position_pct
        
        if invest_amount > self.cash:
            invest_amount = self.cash * 0.95  # 留一些现金
        
        shares = invest_amount / execution_price
        value = shares * execution_price
        commission = value * self.commission_rate
        total_cost = value + commission
        
        if total_cost > self.cash:
            return False
        
        # 执行买入
        self.cash -= total_cost
        self.positions[sector] = Position(
            sector=sector,
            shares=shares,
            avg_cost=execution_price,
            current_price=execution_price,
            market_value=value,
            unrealized_pnl=0
        )
        
        self.trades.append(Trade(
            date=date,
            sector=sector,
            action='buy',
            price=execution_price,
            shares=shares,
            value=value,
            commission=commission
        ))
        
        logger.debug(f"买入 {sector}: {shares:.2f}股 @ {execution_price:.2f}, 金额: {value:.2f}")
        return True
    
    def sell(self, sector: str, price: float, date: datetime, 
             reason: str = '') -> bool:
        """
        卖出
        
        Args:
            sector: 板块名称
            price: 卖出价格
            date: 日期
            reason: 卖出原因
        """
        if sector not in self.positions:
            return False
        
        position = self.positions[sector]
        
        # 考虑滑点
        execution_price = price * (1 - self.slippage)
        value = position.shares * execution_price
        commission = value * self.commission_rate
        
        # 实现盈亏
        realized_pnl = (execution_price - position.avg_cost) * position.shares - commission
        
        # 执行卖出
        self.cash += value - commission
        position.realized_pnl = realized_pnl
        
        self.trades.append(Trade(
            date=date,
            sector=sector,
            action='sell',
            price=execution_price,
            shares=position.shares,
            value=value,
            commission=commission
        ))
        
        logger.debug(f"卖出 {sector}: {position.shares:.2f}股 @ {execution_price:.2f}, "
                    f"盈亏: {realized_pnl:.2f}, 原因: {reason}")
        
        del self.positions[sector]
        return True
    
    def update_positions(self, market_data: pd.DataFrame, date: datetime):
        """更新持仓市值"""
        self.current_date = date
        
        for sector, position in list(self.positions.items()):
            # 获取当日价格
            sector_data = market_data[market_data['sector'] == sector]
            if sector_data.empty:
                continue
            
            current_price = sector_data['close'].values[0]
            position.current_price = current_price
            position.market_value = position.shares * current_price
            position.unrealized_pnl = (current_price - position.avg_cost) * position.shares
            
            # 检查止损止盈
            pnl_pct = position.unrealized_pnl / (position.shares * position.avg_cost)
            
            if pnl_pct <= -self.stop_loss:
                self.sell(sector, current_price, date, reason='stop_loss')
            elif pnl_pct >= self.take_profit:
                self.sell(sector, current_price, date, reason='take_profit')
        
        # 记录净值
        self.daily_nav.append({
            'date': date,
            'nav': self.get_nav(),
            'cash': self.cash,
            'positions_value': self.get_portfolio_value() - self.cash,
            'total_value': self.get_portfolio_value()
        })
    
    def generate_signals(self, predictions: pd.DataFrame, date: datetime) -> List[str]:
        """
        根据预测生成交易信号
        
        Args:
            predictions: DataFrame with columns [sector, prediction_prob]
            date: 当前日期
        
        Returns:
            买入信号列表 (板块名称)
        """
        # 按预测概率排序
        sorted_preds = predictions.sort_values('prediction_prob', ascending=False)
        
        # 选择 top N
        buy_signals = sorted_preds.head(self.max_positions)['sector'].tolist()
        
        return buy_signals
    
    def run(self, price_data: pd.DataFrame, predictions: pd.DataFrame):
        """
        运行回测
        
        Args:
            price_data: 板块价格数据
            predictions: 预测结果 (date, sector, prediction_prob)
        """
        self.reset()
        
        # 确保日期列格式正确
        price_data['date'] = pd.to_datetime(price_data['date'])
        predictions['date'] = pd.to_datetime(predictions['date'])
        
        # 按日期遍历
        dates = sorted(price_data['date'].unique())
        
        for date in dates:
            # 当日市场数据
            day_data = price_data[price_data['date'] == date]
            
            # 当日预测
            day_preds = predictions[predictions['date'] == date]
            
            # 更新持仓
            self.update_positions(day_data, date)
            
            # 生成信号
            if not day_preds.empty:
                buy_signals = self.generate_signals(day_preds, date)
                
                # 卖出不在信号中的持仓
                for sector in list(self.positions.keys()):
                    if sector not in buy_signals:
                        sector_price = day_data[day_data['sector'] == sector]['close']
                        if not sector_price.empty:
                            self.sell(sector, sector_price.values[0], date, reason='signal_exit')
                
                # 买入新信号
                for sector in buy_signals:
                    if sector not in self.positions:
                        sector_price = day_data[day_data['sector'] == sector]['close']
                        if not sector_price.empty:
                            self.buy(sector, sector_price.values[0], date)
        
        # 最后一天清仓
        if self.positions:
            last_date = dates[-1]
            last_data = price_data[price_data['date'] == last_date]
            for sector in list(self.positions.keys()):
                sector_price = last_data[last_data['sector'] == sector]['close']
                if not sector_price.empty:
                    self.sell(sector, sector_price.values[0], last_date, reason='end_of_backtest')
        
        return self.get_results()
    
    def get_results(self) -> Dict:
        """获取回测结果"""
        nav_df = pd.DataFrame(self.daily_nav)
        
        if nav_df.empty:
            return {}
        
        nav_df['returns'] = nav_df['nav'].pct_change()
        
        # 计算指标
        total_return = (nav_df['nav'].iloc[-1] - 1) * 100
        annual_return = (nav_df['nav'].iloc[-1] ** (252 / len(nav_df)) - 1) * 100
        
        returns = nav_df['returns'].dropna()
        volatility = returns.std() * np.sqrt(252) * 100
        sharpe_ratio = (returns.mean() * 252) / (returns.std() * np.sqrt(252)) if returns.std() != 0 else 0
        
        # 最大回撤
        cummax = nav_df['nav'].cummax()
        drawdown = (nav_df['nav'] - cummax) / cummax
        max_drawdown = drawdown.min() * 100
        
        # 胜率
        win_rate = (returns > 0).mean() * 100
        
        # 盈亏比
        avg_win = returns[returns > 0].mean() if (returns > 0).any() else 0
        avg_loss = abs(returns[returns < 0].mean()) if (returns < 0).any() else 1
        profit_loss_ratio = avg_win / avg_loss if avg_loss != 0 else 0
        
        # 交易统计
        total_trades = len([t for t in self.trades if t.action == 'sell'])
        
        results = {
            'total_return_pct': total_return,
            'annual_return_pct': annual_return,
            'volatility_pct': volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown_pct': max_drawdown,
            'win_rate_pct': win_rate,
            'profit_loss_ratio': profit_loss_ratio,
            'total_trades': total_trades,
            'final_nav': nav_df['nav'].iloc[-1],
            'nav_curve': nav_df
        }
        
        return results
    
    def print_results(self, results: Dict):
        """打印回测结果"""
        logger.info("\n" + "="*50)
        logger.info("回测结果")
        logger.info("="*50)
        logger.info(f"总收益率:     {results['total_return_pct']:+.2f}%")
        logger.info(f"年化收益率:   {results['annual_return_pct']:+.2f}%")
        logger.info(f"波动率:       {results['volatility_pct']:.2f}%")
        logger.info(f"夏普比率:     {results['sharpe_ratio']:.3f}")
        logger.info(f"最大回撤:     {results['max_drawdown_pct']:.2f}%")
        logger.info(f"胜率:         {results['win_rate_pct']:.1f}%")
        logger.info(f"盈亏比:       {results['profit_loss_ratio']:.2f}")
        logger.info(f"总交易次数:   {results['total_trades']}")
        logger.info(f"最终净值:     {results['final_nav']:.4f}")
        logger.info("="*50)
    
    def save_results(self, results: Dict, path: str):
        """保存回测结果"""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        
        # 保存净值曲线
        nav_df = results['nav_curve']
        nav_df.to_csv(path, index=False, encoding='utf-8-sig')
        
        # 保存交易记录
        if self.trades:
            trades_df = pd.DataFrame([t.__dict__ for t in self.trades])
            trades_path = Path(path).parent / 'trades.csv'
            trades_df.to_csv(trades_path, index=False, encoding='utf-8-sig')
        
        logger.info(f"回测结果已保存: {path}")


if __name__ == '__main__':
    # 测试回测
    from data.fetcher import DataFetcher
    
    fetcher = DataFetcher()
    df = fetcher.load_data('sector_data.parquet')
    
    if not df.empty:
        # 模拟预测数据
        predictions = df[['date', 'sector', 'close']].copy()
        np.random.seed(42)
        predictions['prediction_prob'] = np.random.random(len(predictions))
        
        # 运行回测
        backtester = Backtester()
        results = backtester.run(df, predictions)
        
        if results:
            backtester.print_results(results)
