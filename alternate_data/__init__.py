"""Alternate Data Sources for PHARMA-BRAIN"""

# Legacy modules (basic)
from brain_alpha.alternate_data.clinical_fetcher import ClinicalFetcher
from brain_alpha.alternate_data.news_fetcher import NewsFetcher
from brain_alpha.alternate_data.sentiment_analyzer import SentimentAnalyzer

# Advanced modules (professional)
from brain_alpha.alternate_data.advanced_news_aggregator import AdvancedNewsAggregator
from brain_alpha.alternate_data.advanced_sentiment import AdvancedSentimentAnalyzer
from brain_alpha.alternate_data.pharma_intelligence import PharmaIntelligence, QuantitativeNewsSignals

__all__ = [
    # Basic
    'ClinicalFetcher', 'NewsFetcher', 'SentimentAnalyzer',
    # Advanced
    'AdvancedNewsAggregator', 'AdvancedSentimentAnalyzer',
    'PharmaIntelligence', 'QuantitativeNewsSignals'
]
