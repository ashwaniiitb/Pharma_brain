"""Sentiment Analyzer - Keyword-based NLP"""

from typing import Dict, List


class SentimentAnalyzer:
    """Analyze sentiment using keyword matching"""
    
    POSITIVE_KEYWORDS = [
        'approval', 'approved', 'growth', 'profit', 'success', 'launch', 'launched',
        'breakthrough', 'positive', 'gains', 'rise', 'surge', 'boost', 'strong',
        'partnership', 'deal', 'agreement', 'milestone', 'expansion', 'upgrade',
        'beat', 'exceed', 'record', 'highest', 'innovation', 'promising'
    ]
    
    NEGATIVE_KEYWORDS = [
        'lawsuit', 'litigation', 'decline', 'loss', 'fail', 'failed', 'failure',
        'recall', 'warning', 'downgrade', 'cut', 'fall', 'drop', 'miss', 'missed',
        'concern', 'worry', 'risk', 'crisis', 'scandal', 'fraud', 'penalty',
        'rejected', 'reject', 'suspended', 'delay', 'setback', 'negative'
    ]
    
    def analyze_text_sentiment(self, text: str) -> float:
        """
        Analyze sentiment of text
        Returns: score from -1 (negative) to +1 (positive)
        """
        if not text:
            return 0.0
        
        text_lower = text.lower()
        
        positive_count = sum(1 for kw in self.POSITIVE_KEYWORDS if kw in text_lower)
        negative_count = sum(1 for kw in self.NEGATIVE_KEYWORDS if kw in text_lower)
        
        total = positive_count + negative_count
        
        if total == 0:
            return 0.0
        
        score = (positive_count - negative_count) / total
        
        return round(score, 3)
    
    def analyze_articles_sentiment(self, articles: List[Dict]) -> Dict:
        """Analyze sentiment across multiple articles"""
        if not articles:
            return {'score': 0.0, 'positive': 0, 'negative': 0, 'neutral': 0}
        
        sentiments = []
        positive = 0
        negative = 0
        neutral = 0
        
        for article in articles:
            text = article.get('title', '') + ' ' + article.get('summary', '')
            score = self.analyze_text_sentiment(text)
            
            sentiments.append(score)
            
            if score > 0.2:
                positive += 1
            elif score < -0.2:
                negative += 1
            else:
                neutral += 1
        
        avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else 0.0
        
        return {
            'score': round(avg_sentiment, 3),
            'positive': positive,
            'negative': negative,
            'neutral': neutral,
            'total_articles': len(articles)
        }

