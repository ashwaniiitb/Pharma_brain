"""
Strategy Engine for PHARMA-BRAIN
NO LOOKAHEAD BIAS - Only uses data available at rebalance time
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple


class StrategyEngine:
    """
    Professional strategy implementation with proper bias control
    """
    
    def __init__(self, universe_data: pd.DataFrame):
        """
        Args:
            universe_data: DataFrame with columns [date, fid, ticker, name, price, rsi, return_3m, 
                          volatility, technical_score, clinical_trials, clinical_score, 
                          composite_alpha, action, position_size]
        """
        self.data = universe_data.copy()
        self.rebalance_dates = {}
        
        # Add proxy fundamental scores (based on price performance + clinical strength)
        self.data['quality_proxy'] = (
            self.data['clinical_score'] * 100 * 0.6 +  # R&D pipeline = quality
            self.data['technical_score'] * 50 * 0.4    # Technical strength
        )
        
    # =========================================================================
    # MOMENTUM STRATEGIES
    # =========================================================================
    
    def momentum_pulse(self, rebalance_date: str, top_n: int = 10, 
                       cash_threshold: float = 0.3) -> Dict:
        """
        Strategy 1: Momentum Pulse
        - Weekly rebalance
        - High momentum stocks
        - Cash call when market unfavorable
        """
        # Get data ONLY up to rebalance date (no lookahead)
        available_data = self.data[self.data['date'] <= rebalance_date].copy()
        latest = available_data.groupby('fid').last().reset_index()
        
        # Market regime check (using sector average momentum)
        sector_momentum = latest['return_3m'].mean()
        
        # Cash call logic
        if sector_momentum < cash_threshold:
            cash_allocation = min(50, (cash_threshold - sector_momentum) * 100)
        else:
            cash_allocation = 0
        
        # Select high momentum stocks
        equity_allocation = 100 - cash_allocation
        latest_sorted = latest.sort_values('return_3m', ascending=False)
        
        # Top N stocks with positive momentum
        positive_momentum = latest_sorted[latest_sorted['return_3m'] > 0].head(top_n)
        
        if len(positive_momentum) == 0:
            # All stocks negative, go to cash
            return {
                'strategy': 'Momentum Pulse',
                'date': rebalance_date,
                'cash_pct': 100,
                'holdings': [],
                'sector_momentum': round(sector_momentum, 2),
                'signal': 'DEFENSIVE - Full cash'
            }
        
        # Equal weight allocation
        weight_per_stock = equity_allocation / len(positive_momentum)
        
        holdings = []
        for _, stock in positive_momentum.iterrows():
            holdings.append({
                'ticker': stock['ticker'],
                'fid': stock['fid'],
                'weight': round(weight_per_stock, 2),
                'momentum': round(stock['return_3m'], 2),
                'rsi': round(stock['rsi'], 1)
            })
        
        return {
            'strategy': 'Momentum Pulse',
            'date': rebalance_date,
            'cash_pct': round(cash_allocation, 1),
            'holdings': holdings,
            'sector_momentum': round(sector_momentum, 2),
            'signal': 'AGGRESSIVE' if cash_allocation == 0 else 'DEFENSIVE'
        }
    
    def earnings_accelerator(self, rebalance_date: str, top_n: int = 15) -> Dict:
        """
        Strategy 2: Earnings Accelerator
        - Quarterly rebalance
        - Highest earnings momentum (Quality + Growth)
        - No cash calls
        """
        available_data = self.data[self.data['date'] <= rebalance_date].copy()
        latest = available_data.groupby('fid').last().reset_index()
        
        # Earnings momentum proxy = Quality * Growth momentum
        latest['earnings_momentum'] = latest['quality_proxy'] * (1 + latest['return_3m']/100)
        
        # Select top stocks by earnings momentum
        top_stocks = latest.nlargest(top_n, 'earnings_momentum')
        
        weight = 100 / len(top_stocks)
        holdings = []
        
        for _, stock in top_stocks.iterrows():
            holdings.append({
                'ticker': stock['ticker'],
                'fid': stock['fid'],
                'weight': round(weight, 2),
                'quality_proxy': round(stock['quality_proxy'], 2),
                'momentum': round(stock['return_3m'], 2),
                'earnings_momentum': round(stock['earnings_momentum'], 2)
            })
        
        return {
            'strategy': 'Earnings Accelerator',
            'date': rebalance_date,
            'cash_pct': 0,
            'holdings': holdings,
            'avg_quality': round(top_stocks['quality_proxy'].mean(), 2)
        }
    
    def fundamentals_on_move(self, rebalance_date: str, top_n: int = 12) -> Dict:
        """
        Strategy 3: Fundamentals on the Move
        - Quarterly rebalance
        - Improving fundamentals (quality proxy) + price movement
        - No cash calls
        """
        available_data = self.data[self.data['date'] <= rebalance_date].copy()
        latest = available_data.groupby('fid').last().reset_index()
        
        # Composite score: Quality + momentum
        latest['fundamental_momentum'] = (
            latest['quality_proxy'] * 0.6 +
            latest['return_3m'] * 0.4
        )
        
        # Filter: positive momentum AND good quality
        filtered = latest[
            (latest['return_3m'] > 0) &
            (latest['quality_proxy'] > latest['quality_proxy'].quantile(0.4))
        ]
        
        top_stocks = filtered.nlargest(top_n, 'fundamental_momentum')
        
        if len(top_stocks) == 0:
            # Fallback to best quality
            top_stocks = latest.nlargest(top_n, 'quality_proxy')
        
        weight = 100 / len(top_stocks)
        holdings = []
        
        for _, stock in top_stocks.iterrows():
            holdings.append({
                'ticker': stock['ticker'],
                'fid': stock['fid'],
                'weight': round(weight, 2),
                'quality_proxy': round(stock['quality_proxy'], 2),
                'momentum': round(stock['return_3m'], 2)
            })
        
        return {
            'strategy': 'Fundamentals on the Move',
            'date': rebalance_date,
            'cash_pct': 0,
            'holdings': holdings,
            'avg_quality': round(top_stocks['quality_proxy'].mean(), 2),
            'avg_momentum': round(top_stocks['return_3m'].mean(), 2)
        }
    
    # =========================================================================
    # MULTI-STYLE STRATEGIES
    # =========================================================================
    
    def momentum_quality(self, rebalance_date: str, top_n: int = 10) -> Dict:
        """
        Strategy 8: Momentum + Quality
        - Monthly rebalance
        - Min exposure in both factors
        - No cash calls
        """
        available_data = self.data[self.data['date'] <= rebalance_date].copy()
        latest = available_data.groupby('fid').last().reset_index()
        
        # Quality score (already calculated)
        latest['quality_score'] = latest['quality_proxy']
        
        # Momentum score (3M return)
        latest['momentum_score'] = latest['return_3m']
        
        # Combined score with minimum thresholds
        # Must meet minimum quality AND momentum
        filtered = latest[
            (latest['quality_score'] > latest['quality_score'].quantile(0.5)) &  # Top 50% quality
            (latest['momentum_score'] > 0)  # Positive momentum
        ]
        
        # Combined ranking
        filtered['combined_rank'] = (
            filtered['quality_score'].rank(pct=True) * 0.5 +
            filtered['momentum_score'].rank(pct=True) * 0.5
        )
        
        top_stocks = filtered.nlargest(top_n, 'combined_rank')
        
        if len(top_stocks) < 5:
            # Fallback: relax momentum requirement
            filtered = latest[latest['quality_score'] > latest['quality_score'].quantile(0.6)]
            top_stocks = filtered.nlargest(top_n, 'quality_score')
        
        weight = 100 / len(top_stocks)
        holdings = []
        
        for _, stock in top_stocks.iterrows():
            holdings.append({
                'ticker': stock['ticker'],
                'fid': stock['fid'],
                'weight': round(weight, 2),
                'quality_score': round(stock['quality_score'], 2),
                'momentum': round(stock['momentum_score'], 2),
                'clinical_score': round(stock['clinical_score'], 3)
            })
        
        return {
            'strategy': 'Momentum + Quality',
            'date': rebalance_date,
            'cash_pct': 0,
            'holdings': holdings,
            'avg_quality': round(top_stocks['quality_score'].mean(), 2),
            'avg_momentum': round(top_stocks['momentum_score'].mean(), 2)
        }
    
    def low_vol_quality(self, rebalance_date: str, top_n: int = 12) -> Dict:
        """
        Strategy 11: Low Vol + Quality
        - Quarterly rebalance
        - Steady returns, defensive
        - No cash calls
        """
        available_data = self.data[self.data['date'] <= rebalance_date].copy()
        latest = available_data.groupby('fid').last().reset_index()
        
        # Quality score
        latest['quality_score'] = latest['quality_proxy']
        
        # Inverse volatility (lower is better)
        latest['low_vol_score'] = 100 / (1 + latest['volatility'])
        
        # Combined score
        filtered = latest[
            (latest['quality_score'] > latest['quality_score'].quantile(0.3)) &  # Minimum quality
            (latest['volatility'] < latest['volatility'].quantile(0.7))  # Below 70th percentile vol
        ]
        
        filtered['combined_score'] = (
            filtered['quality_score'].rank(pct=True) * 0.6 +
            filtered['low_vol_score'].rank(pct=True) * 0.4
        )
        
        top_stocks = filtered.nlargest(top_n, 'combined_score')
        
        weight = 100 / len(top_stocks)
        holdings = []
        
        for _, stock in top_stocks.iterrows():
            holdings.append({
                'ticker': stock['ticker'],
                'fid': stock['fid'],
                'weight': round(weight, 2),
                'quality_score': round(stock['quality_score'], 2),
                'volatility': round(stock['volatility'], 2)
            })
        
        return {
            'strategy': 'Low Vol + Quality',
            'date': rebalance_date,
            'cash_pct': 0,
            'holdings': holdings,
            'avg_volatility': round(top_stocks['volatility'].mean(), 2),
            'avg_quality': round(top_stocks['quality_score'].mean(), 2)
        }
    
    def value_strategy(self, rebalance_date: str, top_n: int = 10) -> Dict:
        """
        Strategy 12: Value Strategy (Warren Buffett)
        - Quarterly rebalance
        - High quality, strong moat, reasonable price
        - No cash calls
        """
        available_data = self.data[self.data['date'] <= rebalance_date].copy()
        latest = available_data.groupby('fid').last().reset_index()
        
        # Buffett criteria: Quality + Moat + Price
        latest['buffett_score'] = (
            latest['quality_proxy'] * 0.5 +  # High quality
            latest['clinical_score'] * 100 * 0.3 +  # Moat (R&D pipeline)
            (50 - latest['rsi']) * 0.2  # Not overbought
        )
        
        # Filter: Must have minimum quality
        filtered = latest[latest['quality_proxy'] > latest['quality_proxy'].quantile(0.5)]
        
        top_stocks = filtered.nlargest(top_n, 'buffett_score')
        
        weight = 100 / len(top_stocks)
        holdings = []
        
        for _, stock in top_stocks.iterrows():
            holdings.append({
                'ticker': stock['ticker'],
                'fid': stock['fid'],
                'weight': round(weight, 2),
                'quality_score': round(stock['quality_proxy'], 2),
                'clinical_score': round(stock['clinical_score'], 3),
                'rsi': round(stock['rsi'], 1),
                'buffett_score': round(stock['buffett_score'], 2)
            })
        
        return {
            'strategy': 'Value Strategy (Buffett)',
            'date': rebalance_date,
            'cash_pct': 0,
            'holdings': holdings,
            'avg_quality': round(top_stocks['quality_proxy'].mean(), 2)
        }
    
    # =========================================================================
    # PHARMA-SPECIFIC STRATEGIES
    # =========================================================================
    
    def clinical_pipeline_momentum(self, rebalance_date: str, top_n: int = 8) -> Dict:
        """
        Pharma-specific: Strong R&D pipeline + Price momentum
        - Monthly rebalance
        - High clinical score + momentum
        """
        available_data = self.data[self.data['date'] <= rebalance_date].copy()
        latest = available_data.groupby('fid').last().reset_index()
        
        # Pipeline + Momentum
        latest['pipeline_momentum'] = (
            latest['clinical_score'] * 50 +  # Scale clinical score
            latest['return_3m'] * 0.5
        )
        
        # Must have active pipeline
        filtered = latest[latest['clinical_score'] > 0.2]
        
        top_stocks = filtered.nlargest(top_n, 'pipeline_momentum')
        
        weight = 100 / len(top_stocks)
        holdings = []
        
        for _, stock in top_stocks.iterrows():
            holdings.append({
                'ticker': stock['ticker'],
                'fid': stock['fid'],
                'weight': round(weight, 2),
                'clinical_score': round(stock['clinical_score'], 3),
                'momentum': round(stock['return_3m'], 2),
                'clinical_trials': int(stock.get('clinical_trials', 0))
            })
        
        return {
            'strategy': 'Clinical Pipeline + Momentum',
            'date': rebalance_date,
            'cash_pct': 0,
            'holdings': holdings,
            'avg_clinical_score': round(top_stocks['clinical_score'].mean(), 3)
        }
    
    def regulatory_momentum(self, rebalance_date: str, top_n: int = 10) -> Dict:
        """
        Pharma-specific: Regulatory tailwind + Momentum
        - Stocks with no regulatory issues + positive momentum
        """
        available_data = self.data[self.data['date'] <= rebalance_date].copy()
        latest = available_data.groupby('fid').last().reset_index()
        
        # Assume regulatory health = composite_alpha bias (no negative news)
        # In production, integrate with pharma_intelligence regulatory scoring
        latest['regulatory_momentum'] = (
            latest['composite_alpha'] * 50 +
            latest['return_3m'] * 0.5
        )
        
        # Filter: positive composite alpha (good overall health)
        filtered = latest[latest['composite_alpha'] > 0]
        
        top_stocks = filtered.nlargest(top_n, 'regulatory_momentum')
        
        weight = 100 / len(top_stocks)
        holdings = []
        
        for _, stock in top_stocks.iterrows():
            holdings.append({
                'ticker': stock['ticker'],
                'fid': stock['fid'],
                'weight': round(weight, 2),
                'composite_alpha': round(stock['composite_alpha'], 3),
                'momentum': round(stock['return_3m'], 2)
            })
        
        return {
            'strategy': 'Regulatory Momentum',
            'date': rebalance_date,
            'cash_pct': 0,
            'holdings': holdings,
            'avg_alpha': round(top_stocks['composite_alpha'].mean(), 3)
        }


def prepare_strategy_data(pharma_brain, date: str) -> pd.DataFrame:
    """
    Prepare data for strategy engine (no lookahead bias)
    
    Args:
        pharma_brain: PharmaBrain instance
        date: Analysis date
        
    Returns:
        DataFrame ready for strategy engine
    """
    results = pharma_brain.analyze_all_pharma()
    
    # Add date column
    results['date'] = date
    
    return results


def get_available_strategies() -> Dict:
    """Get list of available strategies (only those with real data)"""
    return {
        'momentum_pulse': {
            'name': 'Momentum Pulse',
            'category': 'Momentum',
            'rebalance': 'Weekly',
            'cash_calls': True,
            'description': 'High momentum stocks, shifts to cash when unfavorable',
            'data_required': 'Technical only'
        },
        'low_vol_quality': {
            'name': 'Low Vol + Quality',
            'category': 'Multi-Style',
            'rebalance': 'Quarterly',
            'cash_calls': False,
            'description': 'Low volatility + Clinical pipeline quality',
            'data_required': 'Technical + Clinical'
        },
        'clinical_pipeline_momentum': {
            'name': 'Clinical Pipeline + Momentum',
            'category': 'Pharma-Specific',
            'rebalance': 'Monthly',
            'cash_calls': False,
            'description': 'Strong R&D pipeline + Price momentum',
            'data_required': 'Technical + Clinical'
        },
        'regulatory_momentum': {
            'name': 'Regulatory Momentum',
            'category': 'Pharma-Specific',
            'rebalance': 'Monthly',
            'cash_calls': False,
            'description': 'Positive composite alpha + Momentum',
            'data_required': 'Technical + Composite'
        }
    }

