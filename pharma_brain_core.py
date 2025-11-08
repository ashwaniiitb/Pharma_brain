"""
PHARMA-BRAIN Core Engine
Real data from yfinance (technical) + ClinicalTrials.gov (alternate)
NO database dependency!
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import warnings
warnings.filterwarnings('ignore')


class PharmaBrain:
    """
    PHARMA-BRAIN using yfinance for REAL market data
    + ClinicalTrials.gov for REAL alternate data
    """
    
    # 42 Active pharma stocks with verified NSE tickers (yfinance validated)
    PHARMA_STOCKS = {
        # Top 10 Large Cap
        'SUNPHARMA.NS': {'fid': 4325, 'name': 'Sun Pharmaceuticals Industries Ltd'},
        'DRREDDY.NS': {'fid': 815, 'name': 'Dr Reddys Laboratories Ltd'},
        'CIPLA.NS': {'fid': 114, 'name': 'Cipla Ltd'},
        'DIVISLAB.NS': {'fid': 21188, 'name': 'Divis Laboratories Ltd'},
        'LUPIN.NS': {'fid': 3026, 'name': 'Lupin Ltd'},
        'TORNTPHARM.NS': {'fid': 3616, 'name': 'Torrent Pharmaceuticals Ltd'},
        'ALKEM.NS': {'fid': 19299, 'name': 'Alkem Laboratories Ltd'},
        'GLENMARK.NS': {'fid': 20600, 'name': 'Glenmark Pharmaceuticals Ltd'},
        'AUROPHARMA.NS': {'fid': 4666, 'name': 'Aurobindo Pharma Ltd'},
        'ZYDUSLIFE.NS': {'fid': 20883, 'name': 'Zydus Lifesciences Ltd'},
        
        # Mid Cap
        'MANKIND.NS': {'fid': 38451, 'name': 'Mankind Pharma Ltd'},
        'IPCALAB.NS': {'fid': 3617, 'name': 'Ipca Laboratories Ltd'},
        'AJANTPHARM.NS': {'fid': 13504, 'name': 'Ajanta Pharma Ltd'},
        'BIOCON.NS': {'fid': 14801, 'name': 'Biocon Ltd'},
        'GLAND.NS': {'fid': 14546, 'name': 'Gland Pharma Ltd'},
        'LAURUSLABS.NS': {'fid': 45955, 'name': 'Laurus Labs Ltd'},
        'APLLTD.NS': {'fid': 40294, 'name': 'Alembic Pharmaceuticals Ltd'},
        'NATCOPHARM.NS': {'fid': 4684, 'name': 'Natco Pharma Ltd'},
        'CAPLIPOINT.NS': {'fid': 4464, 'name': 'Caplin Point Laboratories Ltd'},
        'JBCHEPHARM.NS': {'fid': 303, 'name': 'J B Chemicals & Pharmaceuticals Ltd'},
        'ERIS.NS': {'fid': 66197, 'name': 'ERIS Lifesciences Ltd'},
        'WOCKPHARMA.NS': {'fid': 8021, 'name': 'Wockhardt Ltd'},
        
        # MNC Pharma (High Quality)
        'ABBOTINDIA.NS': {'fid': 90, 'name': 'Abbott India Ltd'},
        'PFIZER.NS': {'fid': 434, 'name': 'Pfizer Ltd'},
        'SANOFI.NS': {'fid': 256, 'name': 'Sanofi India Ltd'},
        'GLAXO.NS': {'fid': 195, 'name': 'Glaxosmithkline Pharmaceuticals Ltd'},
        
        # Small Cap & Emerging
        'GRANULES.NS': {'fid': 12632, 'name': 'Granules India Ltd'},
        'FDC.NS': {'fid': 14482, 'name': 'FDC Ltd'},
        'AARTIDRUGS.NS': {'fid': 2975, 'name': 'Aarti Drugs Ltd'},
        'SEQUENT.NS': {'fid': 2086, 'name': 'Sequent Scientific Ltd'},
        'INDOCO.NS': {'fid': 12579, 'name': 'Indoco Remedies Ltd'},
        'SHILPAMED.NS': {'fid': 5031, 'name': 'Shilpa Medicare Ltd'},
        'SUVEN.NS': {'fid': 4916, 'name': 'Suven Pharmaceuticals Ltd'},
        'MARKSANS.NS': {'fid': 3285, 'name': 'Marksans Pharma Ltd'},
        'HIKAL.NS': {'fid': 4401, 'name': 'Hikal Ltd'},
        'IOLCP.NS': {'fid': 1973, 'name': 'IOL Chemicals & Pharmaceuticals Ltd'},
        'SOLARA.NS': {'fid': 70281, 'name': 'Solara Active Pharma Sciences Ltd'},
        'CONCORDBIO.NS': {'fid': 72610, 'name': 'Concord Biotech Ltd'},
        'MEDPLUS.NS': {'fid': 34531, 'name': 'Medplus Health Services Ltd'},
        'ADVENZYMES.NS': {'fid': 19816, 'name': 'Advanced Enzyme Technologies Ltd'},
        'ALEMBICLTD.NS': {'fid': 632, 'name': 'Alembic Ltd'},
    }
    
    def __init__(self):
        """Initialize PHARMA-BRAIN"""
        print("🧠 PHARMA-BRAIN: BeyondIRR Initializing...")
        print(f"✓ Tracking {len(self.PHARMA_STOCKS)} pharma stocks (Top 10 Large + 12 Mid + 4 MNC + 16 Small/Emerging)")
        print("✓ Using yfinance for REAL technical data (live NSE prices)")
        print("✓ Using ClinicalTrials.gov for REAL alternate data (live clinical trials)")
        
        self.regime = 'Sideways'
        self.regime_weights = {
            'Bull': {'technical': 0.60, 'alternate': 0.40},
            'Bear': {'technical': 0.50, 'alternate': 0.50},
            'Sideways': {'technical': 0.65, 'alternate': 0.35},
            'VolSpike': {'technical': 0.45, 'alternate': 0.55},
            'EventRegime': {'technical': 0.40, 'alternate': 0.60}
        }
    
    def get_technical_data(self, ticker: str, period: str = '1y') -> Dict:
        """
        Fetch REAL technical data from yfinance
        
        Args:
            ticker: NSE ticker (e.g., 'CIPLA.NS')
            period: Data period ('1mo', '3mo', '6mo', '1y', '2y')
            
        Returns:
            Dict with technical indicators
        """
        try:
            # Download REAL data from Yahoo Finance
            stock = yf.Ticker(ticker)
            hist = stock.history(period=period)
            
            if hist.empty:
                return {'error': 'No data available'}
            
            # Calculate technical indicators from REAL price data
            latest = hist.iloc[-1]
            
            tech = {
                'ticker': ticker,
                'current_price': float(latest['Close']),
                'volume': int(latest['Volume']),
                'date': hist.index[-1].strftime('%Y-%m-%d')
            }
            
            # Moving Averages (REAL calculation)
            if len(hist) >= 20:
                tech['sma_20'] = float(hist['Close'].tail(20).mean())
                tech['price_vs_sma20'] = ((tech['current_price'] / tech['sma_20']) - 1) * 100
            
            if len(hist) >= 50:
                tech['sma_50'] = float(hist['Close'].tail(50).mean())
                tech['price_vs_sma50'] = ((tech['current_price'] / tech['sma_50']) - 1) * 100
            
            if len(hist) >= 200:
                tech['sma_200'] = float(hist['Close'].tail(200).mean())
                tech['price_vs_sma200'] = ((tech['current_price'] / tech['sma_200']) - 1) * 100
            
            # RSI (REAL calculation)
            if len(hist) >= 14:
                delta = hist['Close'].diff()
                gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
                rs = gain / loss
                tech['rsi_14'] = float(100 - (100 / (1 + rs.iloc[-1])))
            
            # Returns (REAL calculation)
            if len(hist) >= 20:
                tech['return_1m'] = float(((latest['Close'] / hist['Close'].iloc[-20]) - 1) * 100)
            
            if len(hist) >= 60:
                tech['return_3m'] = float(((latest['Close'] / hist['Close'].iloc[-60]) - 1) * 100)
            
            if len(hist) >= 252:
                tech['return_1y'] = float(((latest['Close'] / hist['Close'].iloc[-252]) - 1) * 100)
            
            # Volatility (REAL calculation)
            if len(hist) >= 20:
                returns = hist['Close'].pct_change()
                tech['volatility_20d'] = float(returns.tail(20).std() * np.sqrt(252) * 100)
            
            # 52 Week High/Low (REAL data)
            if len(hist) >= 252:
                tech['52w_high'] = float(hist['High'].tail(252).max())
                tech['52w_low'] = float(hist['Low'].tail(252).min())
                tech['pct_from_52w_high'] = ((tech['current_price'] / tech['52w_high']) - 1) * 100
            
            return tech
            
        except Exception as e:
            print(f"⚠ Error fetching {ticker}: {e}")
            return {'error': str(e)}
    
    def calculate_technical_score(self, tech_data: Dict) -> Tuple[float, Dict]:
        """Calculate technical signal score from REAL data"""
        if 'error' in tech_data:
            return 0.0, {}
        
        score = 0
        signals = {}
        count = 0
        
        # RSI signal
        if 'rsi_14' in tech_data:
            rsi = tech_data['rsi_14']
            if rsi < 30:
                rsi_signal = 0.8
            elif rsi < 40:
                rsi_signal = 0.3
            elif rsi > 70:
                rsi_signal = -0.8
            elif rsi > 60:
                rsi_signal = -0.3
            else:
                rsi_signal = 0
            
            signals['rsi'] = {'value': rsi, 'signal': rsi_signal}
            score += rsi_signal * 0.3
            count += 1
        
        # Moving Average signals
        ma_signals = []
        for ma_key in ['price_vs_sma20', 'price_vs_sma50', 'price_vs_sma200']:
            if ma_key in tech_data:
                pct = tech_data[ma_key]
                ma_signal = np.clip(pct / 10, -1, 1)
                ma_signals.append(ma_signal)
                signals[ma_key] = ma_signal
        
        if ma_signals:
            score += np.mean(ma_signals) * 0.4
            count += 1
        
        # Momentum (returns)
        if 'return_3m' in tech_data:
            ret = tech_data['return_3m']
            mom_signal = np.clip(ret / 20, -1, 1)
            signals['momentum'] = mom_signal
            score += mom_signal * 0.3
            count += 1
        
        final_score = score / count if count > 0 else 0
        final_score = np.clip(final_score, -1, 1)
        
        return final_score, signals
    
    def analyze_stock(self, ticker: str) -> Dict:
        """
        Complete analysis of single pharma stock
        
        Returns:
            Dict with composite alpha and recommendation
        """
        stock_info = self.PHARMA_STOCKS.get(ticker, {})
        
        if not stock_info:
            return {'error': f'Unknown ticker: {ticker}'}
        
        print(f"\n🔍 Analyzing {stock_info['name']}...")
        
        # Get REAL technical data from yfinance
        tech_data = self.get_technical_data(ticker, period='1y')
        
        if 'error' in tech_data:
            return {'error': tech_data['error']}
        
        # Calculate technical score
        tech_score, tech_signals = self.calculate_technical_score(tech_data)
        
        # Get REAL clinical data
        from brain_alpha.alternate_data.clinical_fetcher import ClinicalFetcher
        clinical = ClinicalFetcher()
        clinical_signal = clinical.calculate_clinical_signal(stock_info['fid'], months_back=6)
        
        # Composite alpha (Technical + Alternate)
        weights = self.regime_weights[self.regime]
        composite_alpha = (
            tech_score * weights['technical'] +
            clinical_signal['score'] * weights['alternate']
        )
        
        # Generate recommendation
        recommendation = self._generate_recommendation(composite_alpha, tech_score, clinical_signal['score'])
        
        return {
            'meta': {
                'ticker': ticker,
                'name': stock_info['name'],
                'fid': stock_info['fid'],
                'date': tech_data.get('date'),
                'regime': self.regime
            },
            'technical': {
                'score': round(tech_score, 3),
                'price': tech_data.get('current_price'),
                'rsi': tech_data.get('rsi_14'),
                'sma_20': tech_data.get('sma_20'),
                'return_3m': tech_data.get('return_3m'),
                'volatility': tech_data.get('volatility_20d'),
                'signals': tech_signals
            },
            'alternate': {
                'score': round(clinical_signal['score'], 3),
                'trials_count': clinical_signal['trials_count'],
                'active_trials': clinical_signal['active_trials'],
                'phase3_completed': clinical_signal['completed_phase3'],
                'details': clinical_signal['details']
            },
            'composite_alpha': round(composite_alpha, 3),
            'recommendation': recommendation
        }
    
    def analyze_all_pharma(self) -> pd.DataFrame:
        """Analyze all pharma stocks"""
        results = []
        
        print(f"\n🧠 Analyzing {len(self.PHARMA_STOCKS)} pharma stocks...")
        
        for ticker, info in self.PHARMA_STOCKS.items():
            analysis = self.analyze_stock(ticker)
            
            if 'error' not in analysis:
                results.append({
                    'ticker': ticker,
                    'name': info['name'],
                    'fid': info['fid'],
                    'price': analysis['technical'].get('price'),
                    'rsi': analysis['technical'].get('rsi'),
                    'return_3m': analysis['technical'].get('return_3m'),
                    'volatility': analysis['technical'].get('volatility'),
                    'technical_score': analysis['technical']['score'],
                    'clinical_trials': analysis['alternate']['trials_count'],
                    'clinical_score': analysis['alternate']['score'],
                    'composite_alpha': analysis['composite_alpha'],
                    'action': analysis['recommendation']['action'],
                    'position_size': analysis['recommendation']['position_size']
                })
        
        df = pd.DataFrame(results)
        df = df.sort_values('composite_alpha', ascending=False)
        
        print(f"✓ Analysis complete for {len(df)} stocks")
        return df
    
    def _generate_recommendation(self, alpha: float, tech: float, alt: float) -> Dict:
        """Generate trading recommendation"""
        
        # Dynamic thresholds
        if alpha > 0.4:
            action = 'STRONG_BUY'
            size = min(10, alpha * 20)
        elif alpha > 0.2:
            action = 'BUY'
            size = min(8, alpha * 25)
        elif alpha > 0.05:
            action = 'WEAK_BUY'
            size = min(5, alpha * 30)
        elif alpha < -0.4:
            action = 'STRONG_SELL'
            size = 0
        elif alpha < -0.2:
            action = 'SELL'
            size = 0
        elif alpha < -0.05:
            action = 'WEAK_SELL'
            size = 0
        else:
            action = 'HOLD'
            size = 0
        
        # Risk parameters
        stop_loss = 3.5 + (1 - abs(alpha)) * 1.5
        take_profit = abs(alpha) * 12
        
        # Rationale
        rationale_parts = []
        if abs(tech) > 0.3:
            rationale_parts.append(f"Technical {'bullish' if tech > 0 else 'bearish'} ({tech:.2f})")
        if abs(alt) > 0.3:
            rationale_parts.append(f"Clinical pipeline {'strong' if alt > 0 else 'weak'} ({alt:.2f})")
        
        return {
            'action': action,
            'position_size': round(size, 2),
            'stop_loss': round(stop_loss, 2),
            'take_profit': round(take_profit, 2),
            'rationale': '; '.join(rationale_parts) if rationale_parts else 'Neutral signals'
        }

