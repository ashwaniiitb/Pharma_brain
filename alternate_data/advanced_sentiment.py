"""
Advanced Sentiment Analyzer for Pharma Intelligence
Event-driven sentiment with quantitative signals
"""

import re
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
import numpy as np


class AdvancedSentimentAnalyzer:
    """
    Professional sentiment analysis for pharma sector
    - Event categorization
    - Impact scoring
    - Sentiment momentum
    - Quantitative signals
    """
    
    # Pharma-specific sentiment lexicon (weighted by importance)
    SENTIMENT_LEXICON = {
        # Regulatory (High impact)
        'POSITIVE': {
            'regulatory': ['approved', 'approval', 'granted', 'cleared', 'authorized', 'licensed'],
            'clinical': ['success', 'efficacy', 'positive results', 'met endpoints', 'breakthrough'],
            'business': ['profit', 'growth', 'revenue increase', 'margin expansion', 'beat estimates'],
            'product': ['launch', 'introduced', 'marketed', 'commercialized'],
            'partnership': ['partnership', 'collaboration', 'joint venture', 'strategic alliance'],
            'expansion': ['expansion', 'capacity increase', 'new facility', 'scale up'],
            'market': ['market share gain', 'market leader', 'competitive advantage']
        },
        'NEGATIVE': {
            'regulatory': ['rejected', 'denial', 'warning letter', 'import alert', 'non-compliance'],
            'clinical': ['failed', 'adverse events', 'safety concerns', 'discontinued', 'setback'],
            'business': ['loss', 'decline', 'revenue drop', 'missed estimates', 'downgrade'],
            'quality': ['recall', 'contamination', 'defect', 'quality issue', 'inspection failure'],
            'litigation': ['lawsuit', 'legal action', 'penalty', 'fine', 'settlement'],
            'competition': ['generic competition', 'patent expiry', 'market share loss'],
            'financial': ['debt', 'cash burn', 'impairment', 'write-off']
        }
    }
    
    # Event impact weights (how much each event type affects stock)
    EVENT_IMPACT_WEIGHTS = {
        'REGULATORY': 0.35,      # Highest impact (FDA approvals, etc.)
        'CLINICAL': 0.30,         # High impact (trial results)
        'EARNINGS': 0.25,         # Moderate impact
        'PRODUCT_LAUNCH': 0.20,   # Moderate impact
        'M&A': 0.30,              # High impact
        'LITIGATION': 0.25,       # Moderate negative impact
        'PATENT': 0.30,           # High impact (patent protection)
        'RECALL': 0.35,           # Highest negative impact
        'MANUFACTURING': 0.15,    # Lower impact
        'EXPORT': 0.20,           # Moderate impact
        'GENERAL': 0.10           # Low impact
    }
    
    def __init__(self):
        self.sentiment_history = {}  # Track sentiment over time
    
    def analyze_article(self, article: Dict) -> Dict:
        """
        Deep analysis of single article
        Returns: sentiment, confidence, impact_score, key_phrases
        """
        text = article.get('title', '') + ' ' + article.get('summary', '')
        category = article.get('category', 'GENERAL')
        
        # Base sentiment
        sentiment_score, key_phrases = self._calculate_sentiment(text)
        
        # Adjust by category importance
        impact_weight = self.EVENT_IMPACT_WEIGHTS.get(category, 0.10)
        impact_adjusted_sentiment = sentiment_score * (1 + impact_weight)
        
        # Confidence based on text length and keyword density
        confidence = self._calculate_confidence(text, key_phrases)
        
        # Event-specific signals
        event_signals = self._extract_event_signals(text, category)
        
        return {
            'sentiment_score': round(np.clip(sentiment_score, -1, 1), 3),
            'impact_adjusted_score': round(np.clip(impact_adjusted_sentiment, -1, 1), 3),
            'confidence': round(confidence, 3),
            'category': category,
            'impact_weight': impact_weight,
            'key_phrases': key_phrases,
            'event_signals': event_signals,
            'signal_strength': self._get_signal_strength(impact_adjusted_sentiment, confidence)
        }
    
    def _calculate_sentiment(self, text: str) -> Tuple[float, List[str]]:
        """Calculate raw sentiment from text"""
        text_lower = text.lower()
        
        positive_matches = []
        negative_matches = []
        
        # Check positive keywords
        for category, keywords in self.SENTIMENT_LEXICON['POSITIVE'].items():
            for kw in keywords:
                if kw in text_lower:
                    positive_matches.append((kw, category))
        
        # Check negative keywords
        for category, keywords in self.SENTIMENT_LEXICON['NEGATIVE'].items():
            for kw in keywords:
                if kw in text_lower:
                    negative_matches.append((kw, category))
        
        # Score calculation (weighted by match count)
        pos_score = len(positive_matches) * 0.15
        neg_score = len(negative_matches) * 0.15
        
        # Negation handling (simple)
        if re.search(r'\b(not|no|never|without)\b', text_lower):
            # Reduce confidence if negations present
            pos_score *= 0.7
            neg_score *= 0.7
        
        sentiment = pos_score - neg_score
        
        # Extract key phrases
        key_phrases = []
        for kw, cat in positive_matches[:3]:
            key_phrases.append(f"✓ {kw} ({cat})")
        for kw, cat in negative_matches[:3]:
            key_phrases.append(f"✗ {kw} ({cat})")
        
        return sentiment, key_phrases
    
    def _calculate_confidence(self, text: str, key_phrases: List[str]) -> float:
        """
        Calculate confidence in sentiment score
        Based on text length, keyword density, specificity
        """
        word_count = len(text.split())
        phrase_count = len(key_phrases)
        
        # Confidence factors
        length_confidence = min(word_count / 100, 1.0)  # More text = more confident
        density_confidence = min(phrase_count / 5, 1.0)  # More matches = more confident
        
        # Check for specific numbers/data (increases confidence)
        has_numbers = bool(re.search(r'\d+%|\d+\.\d+%|\$\d+|₹\d+', text))
        specificity_bonus = 0.2 if has_numbers else 0
        
        confidence = (length_confidence * 0.4 + 
                     density_confidence * 0.4 + 
                     specificity_bonus + 
                     0.2)  # Base confidence
        
        return min(confidence, 1.0)
    
    def _extract_event_signals(self, text: str, category: str) -> Dict:
        """
        Extract specific event signals for quantitative analysis
        """
        signals = {}
        text_lower = text.lower()
        
        # Regulatory signals
        if category == 'REGULATORY':
            if 'fda approval' in text_lower or 'dcgi approval' in text_lower:
                signals['approval_granted'] = True
                signals['signal_type'] = 'MAJOR_POSITIVE'
            elif 'warning letter' in text_lower or 'import alert' in text_lower:
                signals['regulatory_action'] = True
                signals['signal_type'] = 'MAJOR_NEGATIVE'
        
        # Clinical signals
        elif category == 'CLINICAL':
            if 'phase 3' in text_lower:
                signals['phase_3_trial'] = True
                if 'positive' in text_lower or 'success' in text_lower:
                    signals['signal_type'] = 'MAJOR_POSITIVE'
                elif 'failed' in text_lower or 'negative' in text_lower:
                    signals['signal_type'] = 'MAJOR_NEGATIVE'
        
        # Earnings signals
        elif category == 'EARNINGS':
            if 'beat' in text_lower or 'exceeded' in text_lower:
                signals['earnings_beat'] = True
                signals['signal_type'] = 'POSITIVE'
            elif 'missed' in text_lower or 'below' in text_lower:
                signals['earnings_miss'] = True
                signals['signal_type'] = 'NEGATIVE'
        
        # M&A signals
        elif category == 'M&A':
            signals['ma_activity'] = True
            signals['signal_type'] = 'POSITIVE' if 'strategic' in text_lower else 'NEUTRAL'
        
        # Recall signals
        elif category == 'RECALL':
            signals['product_recall'] = True
            signals['signal_type'] = 'MAJOR_NEGATIVE'
        
        return signals
    
    def _get_signal_strength(self, sentiment: float, confidence: float) -> str:
        """
        Classify signal strength for trading decisions
        """
        combined = abs(sentiment) * confidence
        
        if combined > 0.7:
            return 'VERY_STRONG'
        elif combined > 0.5:
            return 'STRONG'
        elif combined > 0.3:
            return 'MODERATE'
        elif combined > 0.1:
            return 'WEAK'
        else:
            return 'NEGLIGIBLE'
    
    def analyze_articles_batch(self, articles: List[Dict]) -> Dict:
        """
        Analyze multiple articles and generate aggregate sentiment
        """
        if not articles:
            return {'error': 'No articles provided'}
        
        analyses = [self.analyze_article(article) for article in articles]
        
        # Aggregate metrics
        sentiments = [a['sentiment_score'] for a in analyses]
        impact_sentiments = [a['impact_adjusted_score'] for a in analyses]
        confidences = [a['confidence'] for a in analyses]
        
        # Weighted average (by confidence)
        if sum(confidences) > 0:
            weighted_sentiment = sum(s * c for s, c in zip(sentiments, confidences)) / sum(confidences)
            weighted_impact = sum(s * c for s, c in zip(impact_sentiments, confidences)) / sum(confidences)
        else:
            weighted_sentiment = 0
            weighted_impact = 0
        
        # Category breakdown
        categories = {}
        for a in analyses:
            cat = a['category']
            categories[cat] = categories.get(cat, 0) + 1
        
        # Sentiment momentum (if history available)
        momentum = self._calculate_momentum(weighted_sentiment)
        
        # Signal classification
        signals = {
            'strong_positive': len([a for a in analyses if a['impact_adjusted_score'] > 0.5]),
            'weak_positive': len([a for a in analyses if 0.1 < a['impact_adjusted_score'] <= 0.5]),
            'neutral': len([a for a in analyses if -0.1 <= a['impact_adjusted_score'] <= 0.1]),
            'weak_negative': len([a for a in analyses if -0.5 <= a['impact_adjusted_score'] < -0.1]),
            'strong_negative': len([a for a in analyses if a['impact_adjusted_score'] < -0.5])
        }
        
        return {
            'total_articles': len(articles),
            'sentiment_score': round(weighted_sentiment, 3),
            'impact_adjusted_sentiment': round(weighted_impact, 3),
            'avg_confidence': round(np.mean(confidences), 3),
            'sentiment_std': round(np.std(sentiments), 3),
            'categories': categories,
            'signals': signals,
            'momentum': momentum,
            'recommendation': self._generate_sentiment_recommendation(weighted_impact, momentum, signals)
        }
    
    def _calculate_momentum(self, current_sentiment: float) -> Dict:
        """
        Calculate sentiment momentum (trend change detection)
        Requires historical data
        """
        # Simplified momentum (in production, track over time)
        return {
            'direction': 'POSITIVE' if current_sentiment > 0 else 'NEGATIVE',
            'strength': abs(current_sentiment),
            'trend': 'IMPROVING' if current_sentiment > 0.2 else 'DETERIORATING' if current_sentiment < -0.2 else 'STABLE'
        }
    
    def _generate_sentiment_recommendation(self, sentiment: float, momentum: Dict, signals: Dict) -> str:
        """
        Generate actionable recommendation from sentiment analysis
        """
        strong_pos = signals.get('strong_positive', 0)
        strong_neg = signals.get('strong_negative', 0)
        
        if sentiment > 0.5 and strong_pos > 2:
            return 'STRONG_BUY_SIGNAL - Multiple positive catalysts'
        elif sentiment > 0.3:
            return 'BUY_SIGNAL - Positive sentiment trend'
        elif sentiment > 0.1:
            return 'WEAK_BUY - Slight positive bias'
        elif sentiment < -0.5 and strong_neg > 2:
            return 'STRONG_SELL_SIGNAL - Multiple negative catalysts'
        elif sentiment < -0.3:
            return 'SELL_SIGNAL - Negative sentiment trend'
        elif sentiment < -0.1:
            return 'WEAK_SELL - Slight negative bias'
        else:
            return 'NEUTRAL - No clear sentiment direction'
    
    def get_event_impact_score(self, article: Dict) -> float:
        """
        Calculate expected price impact from news event
        Returns: Impact score (0.0 to 1.0)
        """
        analysis = self.analyze_article(article)
        
        # Factors: sentiment strength, category importance, confidence
        sentiment_factor = abs(analysis['impact_adjusted_score'])
        confidence_factor = analysis['confidence']
        category_weight = analysis['impact_weight']
        
        # Event-specific multipliers
        event_multiplier = 1.0
        if analysis['event_signals'].get('signal_type') == 'MAJOR_POSITIVE':
            event_multiplier = 1.5
        elif analysis['event_signals'].get('signal_type') == 'MAJOR_NEGATIVE':
            event_multiplier = 1.5
        
        impact = sentiment_factor * confidence_factor * category_weight * event_multiplier
        
        return round(min(impact, 1.0), 3)

