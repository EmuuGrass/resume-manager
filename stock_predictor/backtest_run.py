"""
回测运行脚本
"""
import argparse
import sys
from pathlib import Path
import pandas as pd
import logging

sys.path.insert(0, str(Path(__file__).parent))

from data.fetcher import DataFetcher
from features.technical import FeaturePipeline
from predict import Predictor
from backtest.backtester import Backtester
from config import MODELS_DIR, RESULTS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def run_backtest(start_date, end_date, model_method='ensemble', 
                 initial_capital=1000000, output_dir=None):
    """
    运行回测
    
    Args:
        start_date: 回测开始日期 (YYYYMMDD)
        end_date: 回测结束日期 (YYYYMMDD)
        model_method: 使用的模型方法
        initial_capital: 初始资金
        output_dir: 结果输出目录
    """
    logger.info("="*60)
    logger.info("开始回测")
    logger.info(f"回测区间: {start_date} - {end_date}")
    logger.info(f"模型方法: {model_method}")
    logger.info(f"初始资金: {initial_capital:,.0f}")
    logger.info("="*60)
    
    # 加载数据
    fetcher = DataFetcher()
    df = fetcher.load_data('sector_data.parquet')
    
    if df.empty:
        logger.error("没有历史数据")
        return None
    
    # 过滤回测区间
    df['date'] = pd.to_datetime(df['date'])
    start_dt = pd.to_datetime(start_date)
    end_dt = pd.to_datetime(end_date)
    
    df = df[(df['date'] >= start_dt) & (df['date'] <= end_dt)]
    
    if df.empty:
        logger.error("回测区间内无数据")
        return None
    
    logger.info(f"回测数据: {len(df)} 条记录, {df['sector'].nunique()} 个板块")
    
    # 计算特征
    pipeline = FeaturePipeline()
    features_df = pipeline.process_all_sectors(df, save=False)
    
    if features_df.empty:
        logger.error("特征计算失败")
        return None
    
    # 生成每日预测
    logger.info("生成预测信号...")
    predictor = Predictor()
    
    predictions_list = []
    dates = sorted(features_df['date'].unique())
    
    # 为了模拟历史预测，我们对每一天使用前N天的数据训练模型或直接用当前模型
    # 简化处理：使用预训练模型对所有历史数据进行预测
    predictions = predictor.predict_all_sectors(features_df, method=model_method)
    
    if predictions.empty:
        logger.error("预测失败")
        return None
    
    logger.info(f"生成 {len(predictions)} 个预测信号")
    
    # 运行回测
    backtester = Backtester(config={'initial_capital': initial_capital})
    results = backtester.run(df, predictions)
    
    if not results:
        logger.error("回测执行失败")
        return None
    
    # 打印结果
    backtester.print_results(results)
    
    # 保存结果
    if output_dir is None:
        output_dir = Path(RESULTS_DIR) / f"backtest_{start_date}_{end_date}"
    else:
        output_dir = Path(output_dir)
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    backtester.save_results(results, output_dir / 'nav_curve.csv')
    
    # 保存回测配置
    config = {
        'start_date': start_date,
        'end_date': end_date,
        'model_method': model_method,
        'initial_capital': initial_capital,
        'results': {
            'total_return_pct': results['total_return_pct'],
            'annual_return_pct': results['annual_return_pct'],
            'sharpe_ratio': results['sharpe_ratio'],
            'max_drawdown_pct': results['max_drawdown_pct'],
            'win_rate_pct': results['win_rate_pct'],
            'final_nav': results['final_nav']
        }
    }
    
    import json
    with open(output_dir / 'config.json', 'w') as f:
        json.dump(config, f, indent=2)
    
    logger.info(f"\n回测结果已保存到: {output_dir}")
    
    return results


def compare_strategies(start_date, end_date):
    """对比不同策略的表现"""
    strategies = ['xgboost', 'lightgbm', 'ensemble']
    
    results_summary = []
    
    for strategy in strategies:
        logger.info(f"\n测试策略: {strategy}")
        try:
            results = run_backtest(start_date, end_date, model_method=strategy)
            if results:
                results_summary.append({
                    'strategy': strategy,
                    'total_return': results['total_return_pct'],
                    'sharpe': results['sharpe_ratio'],
                    'max_drawdown': results['max_drawdown_pct']
                })
        except Exception as e:
            logger.error(f"{strategy} 回测失败: {e}")
    
    # 打印对比
    if results_summary:
        logger.info("\n" + "="*60)
        logger.info("策略对比")
        logger.info("="*60)
        
        summary_df = pd.DataFrame(results_summary)
        summary_df = summary_df.sort_values('sharpe', ascending=False)
        
        for _, row in summary_df.iterrows():
            logger.info(f"{row['strategy']:12s}: 收益={row['total_return']:+.2f}%, "
                       f"夏普={row['sharpe']:.3f}, 回撤={row['max_drawdown']:.2f}%")


def main():
    parser = argparse.ArgumentParser(description='运行回测')
    parser.add_argument('--start', type=str, required=True,
                       help='回测开始日期 (YYYYMMDD)')
    parser.add_argument('--end', type=str, required=True,
                       help='回测结束日期 (YYYYMMDD)')
    parser.add_argument('--method', type=str, default='ensemble',
                       choices=['lstm', 'xgboost', 'lightgbm', 'ensemble'],
                       help='使用的模型方法')
    parser.add_argument('--capital', type=float, default=1000000,
                       help='初始资金 (默认100万)')
    parser.add_argument('--output', type=str, default=None,
                       help='输出目录')
    parser.add_argument('--compare', action='store_true',
                       help='对比不同策略')
    
    args = parser.parse_args()
    
    if args.compare:
        compare_strategies(args.start, args.end)
    else:
        run_backtest(
            start_date=args.start,
            end_date=args.end,
            model_method=args.method,
            initial_capital=args.capital,
            output_dir=args.output
        )


if __name__ == '__main__':
    main()
