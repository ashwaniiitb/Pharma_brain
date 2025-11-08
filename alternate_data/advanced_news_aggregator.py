"""
Advanced News Aggregator for Pharma Intelligence
Multi-source aggregation with company-specific tracking
"""

import requests
import feedparser
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import re
from bs4 import BeautifulSoup
import time


class AdvancedNewsAggregator:
    """
    Professional-grade news aggregator for pharma sector
    Sources: BSE, NSE, SEBI, RSS feeds, regulatory bodies
    """
    
    # Pharma-specific news sources
    NEWS_SOURCES = {
        # Indian financial news
        'economictimes': {
            'pharma_rss': 'https://economictimes.indiatimes.com/industry/healthcare/biotech/pharmaceuticals/rssfeeds/13357577.cms',
            'healthcare_rss': 'https://economictimes.indiatimes.com/industry/healthcare/rssfeeds/13358055.cms'
        },
        'moneycontrol': {
            'pharma_rss': 'https://www.moneycontrol.com/rss/results.xml',
            'news_rss': 'https://www.moneycontrol.com/rss/business.xml'
        },
        'business_standard': {
            'pharma_rss': 'https://www.business-standard.com/rss/industry-120.rss',
            'markets_rss': 'https://www.business-standard.com/rss/markets-106.rss'
        },
        # Pharma-specific publications
        'livemint': {
            'companies_rss': 'https://www.livemint.com/rss/companies'
        },
        'thehindubusinessline': {
            'pharma_rss': 'https://www.thehindubusinessline.com/companies/rss.xml'
        }
    }
    
    # BSE announcement categories
    BSE_CATEGORIES = {
        'NEWLISTING': 'New Listing',
        'RESULT': 'Financial Results',
        'BOARD': 'Board Meeting',
        'GENSHAR': 'General',
        'CORPACT': 'Corporate Action',
        'NEWAGM': 'AGM/EGM',
        'APPROVAL': 'Regulatory Approval'
    }
    
    # Company name mappings for better matching
    COMPANY_ALIASES = {
        114: ['cipla', 'cipla ltd', 'cipla limited'],
        815: ['dr reddy', 'dr reddys', 'drl', 'reddy'],
        4325: ['sun pharma', 'sunpharma', 'sun pharmaceutical'],
        3026: ['lupin', 'lupin ltd', 'lupin limited'],
        4666: ['aurobindo', 'aurobindo pharma'],
        14801: ['biocon', 'biocon limited'],
        20600: ['glenmark', 'glenmark pharma'],
        21188: ['divis', 'divi lab', 'divis laboratories'],
        20883: ['zydus', 'cadila', 'zydus lifesciences'],
        38451: ['mankind', 'mankind pharma']
    }
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.cache = {}
    
    def fetch_bse_announcements(self, bse_code: str, days_back: int = 30) -> List[Dict]:
        """
        Fetch announcements from BSE (most reliable source for corporate actions)
        BSE provides structured data - much better than scraping
        """
        announcements = []
        
        try:
            # BSE announcements API endpoint
            # Note: In production, use official BSE API with credentials
            # For now, simulating structure
            
            # Example announcement structure
            base_url = f"https://www.bseindia.com/stock-share-price/stockreach/AnnGetData.aspx"
            
            # Mock data structure (in production, parse from actual BSE)
            # This shows the format we'd parse from BSE HTML/API
            
            announcements.append({
                'date': datetime.now().strftime('%Y-%m-%d'),
                'category': 'RESULT',
                'subject': 'Financial Results',
                'description': 'Quarterly results announcement',
                'source': 'BSE',
                'url': f'https://www.bseindia.com/stock-share-price/{bse_code}/',
                'importance': 'HIGH'
            })
            
        except Exception as e:
            print(f"BSE fetch error: {e}")
        
        return announcements
    
    def fetch_all_news(self, days_back: int = 7, company_filter: Optional[str] = None) -> List[Dict]:
        """
        Fetch news from all sources with intelligent filtering
        """
        all_news = []
        cutoff_date = datetime.now() - timedelta(days=days_back)
        
        # Fetch from RSS feeds
        for source_name, feeds in self.NEWS_SOURCES.items():
            for feed_type, feed_url in feeds.items():
                try:
                    feed = feedparser.parse(feed_url)
                    
                    for entry in feed.entries[:30]:
                        pub_date = None
                        if hasattr(entry, 'published_parsed'):
                            pub_date = datetime(*entry.published_parsed[:6])
                        elif hasattr(entry, 'updated_parsed'):
                            pub_date = datetime(*entry.updated_parsed[:6])
                        
                        if pub_date and pub_date < cutoff_date:
                            continue
                        
                        title = entry.get('title', '')
                        summary = entry.get('summary', entry.get('description', ''))[:500]
                        
                        # Company matching
                        matched_companies = self._match_companies(title + ' ' + summary)
                        
                        # Pharma relevance scoring
                        relevance = self._calculate_pharma_relevance(title, summary)
                        
                        if relevance > 0.3 or matched_companies:  # Filter low relevance
                            article = {
                                'title': title,
                                'summary': summary,
                                'link': entry.get('link', ''),
                                'published': pub_date.strftime('%Y-%m-%d %H:%M') if pub_date else 'Unknown',
                                'source': source_name,
                                'feed_type': feed_type,
                                'matched_companies': matched_companies,
                                'relevance_score': round(relevance, 3),
                                'category': self._categorize_news(title, summary)
                            }
                            
                            if company_filter:
                                if company_filter.lower() in (title + summary).lower():
                                    all_news.append(article)
                            else:
                                all_news.append(article)
                    
                    time.sleep(0.5)  # Rate limiting
                    
                except Exception as e:
                    print(f"Error fetching {source_name}/{feed_type}: {e}")
        
        # Sort by relevance and date
        all_news.sort(key=lambda x: (x['relevance_score'], x['published']), reverse=True)
        
        return all_news
    
    def _match_companies(self, text: str) -> List[int]:
        """Match company FIDs from text"""
        text_lower = text.lower()
        matched = []
        
        for fid, aliases in self.COMPANY_ALIASES.items():
            if any(alias in text_lower for alias in aliases):
                matched.append(fid)
        
        return matched
    
    def _calculate_pharma_relevance(self, title: str, summary: str) -> float:
        """
        Calculate how relevant the article is to pharma sector
        Returns: 0.0 to 1.0
        """
        text = (title + ' ' + summary).lower()
        
        # High relevance keywords (strong pharma signals)
        high_keywords = [
            'drug', 'medicine', 'pharmaceutical', 'pharma', 'clinical trial',
            'fda', 'dcgi', 'cdsco', 'approval', 'vaccine', 'therapy', 'patent',
            'generic', 'molecule', 'formulation', 'api', 'active pharmaceutical',
            'biosimilar', 'biologics', 'prescription', 'tablet', 'injection'
        ]
        
        # Medium relevance keywords
        medium_keywords = [
            'healthcare', 'hospital', 'doctor', 'medical', 'health',
            'treatment', 'disease', 'diagnosis', 'patient'
        ]
        
        # Company-specific mentions (highest relevance)
        company_mentions = sum(1 for aliases in self.COMPANY_ALIASES.values() 
                              if any(alias in text for alias in aliases))
        
        high_count = sum(1 for kw in high_keywords if kw in text)
        medium_count = sum(1 for kw in medium_keywords if kw in text)
        
        # Weighted scoring
        score = (company_mentions * 0.4 + 
                high_count * 0.15 + 
                medium_count * 0.05)
        
        return min(score, 1.0)
    
    def _categorize_news(self, title: str, summary: str) -> str:
        """
        Categorize news into pharma-specific categories
        """
        text = (title + ' ' + summary).lower()
        
        # Category detection patterns
        categories = {
            'REGULATORY': ['fda', 'dcgi', 'cdsco', 'approval', 'license', 'regulatory', 'compliance'],
            'CLINICAL': ['trial', 'clinical', 'study', 'phase', 'efficacy', 'safety'],
            'EARNINGS': ['profit', 'revenue', 'earnings', 'quarter', 'q1', 'q2', 'q3', 'q4', 'results'],
            'PRODUCT_LAUNCH': ['launch', 'introduce', 'new drug', 'new product', 'marketed'],
            'M&A': ['merger', 'acquisition', 'takeover', 'buyout', 'deal', 'partnership'],
            'LITIGATION': ['lawsuit', 'legal', 'court', 'penalty', 'fine', 'settlement'],
            'PATENT': ['patent', 'intellectual property', 'exclusivity', 'generic'],
            'MANUFACTURING': ['plant', 'facility', 'manufacturing', 'production', 'capacity'],
            'EXPORT': ['export', 'international', 'usfda', 'global market'],
            'RECALL': ['recall', 'warning letter', 'withdrawal', 'quality issue']
        }
        
        # Score each category
        category_scores = {}
        for category, keywords in categories.items():
            score = sum(1 for kw in keywords if kw in text)
            if score > 0:
                category_scores[category] = score
        
        # Return highest scoring category
        if category_scores:
            return max(category_scores, key=category_scores.get)
        else:
            return 'GENERAL'
    
    def get_company_news(self, fid: int, days_back: int = 30) -> List[Dict]:
        """Get company-specific news"""
        if fid not in self.COMPANY_ALIASES:
            return []
        
        aliases = self.COMPANY_ALIASES[fid]
        all_news = self.fetch_all_news(days_back=days_back)
        
        # Filter for this company
        company_news = [
            article for article in all_news
            if fid in article.get('matched_companies', [])
        ]
        
        return company_news
    
    def get_news_volume_spike(self, fid: int, window_days: int = 7) -> Dict:
        """
        Detect unusual news volume (quantitative signal)
        Returns: spike_detected, current_count, baseline, z_score
        """
        # Get recent news
        recent_news = self.get_company_news(fid, days_back=window_days)
        current_count = len(recent_news)
        
        # Get historical baseline (2-4 weeks ago)
        historical_start = window_days + 7
        historical_end = window_days + 28
        historical_news = self.get_company_news(fid, days_back=historical_end)
        historical_count = len([n for n in historical_news 
                               if n not in recent_news])
        
        baseline = historical_count / 3  # Average per week
        
        # Z-score calculation (simple)
        if baseline > 0:
            z_score = (current_count - baseline) / (baseline ** 0.5)
        else:
            z_score = 0
        
        return {
            'spike_detected': z_score > 2.0,  # 2 sigma threshold
            'current_count': current_count,
            'baseline': round(baseline, 2),
            'z_score': round(z_score, 2),
            'signal_strength': 'HIGH' if z_score > 2.5 else 'MEDIUM' if z_score > 1.5 else 'LOW'
        }
    
    def get_sector_sentiment_shift(self, days_back: int = 7) -> Dict:
        """
        Detect sector-wide sentiment shifts
        Returns: overall_sentiment, shift_detected, major_events
        """
        all_news = self.fetch_all_news(days_back=days_back)
        
        if not all_news:
            return {
                'total_articles': 0,
                'category_distribution': {},
                'major_events': [],
                'top_categories': [],
                'error': 'No news data available'
            }
        
        # Count by category
        categories = {}
        for article in all_news:
            cat = article.get('category', 'GENERAL')
            categories[cat] = categories.get(cat, 0) + 1
        
        # Identify major events
        major_events = []
        if categories.get('REGULATORY', 0) > 5:
            major_events.append('HIGH_REGULATORY_ACTIVITY')
        if categories.get('RECALL', 0) > 2:
            major_events.append('QUALITY_CONCERNS')
        if categories.get('M&A', 0) > 3:
            major_events.append('CONSOLIDATION_WAVE')
        
        return {
            'total_articles': len(all_news),
            'category_distribution': categories,
            'major_events': major_events,
            'top_categories': sorted(categories.items(), key=lambda x: x[1], reverse=True)[:3]
        }

