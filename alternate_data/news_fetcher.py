"""News Fetcher from Indian Financial RSS Feeds"""

import feedparser
import requests
from datetime import datetime, timedelta
from typing import List, Dict


class NewsFetcher:
    """Fetch REAL news from RSS feeds"""
    
    NEWS_SOURCES = {
        'economictimes': {
            'rss': 'https://economictimes.indiatimes.com/rssfeedstopstories.cms',
            'pharma_rss': 'https://economictimes.indiatimes.com/industry/healthcare/biotech/pharmaceuticals/rssfeeds/13357577.cms'
        },
        'moneycontrol': {
            'rss': 'https://www.moneycontrol.com/rss/business.xml'
        },
        'business_standard': {
            'rss': 'https://www.business-standard.com/rss/markets-106.rss'
        }
    }
    
    PHARMA_KEYWORDS = [
        'pharma', 'pharmaceutical', 'drug', 'medicine', 'clinical', 'trial',
        'FDA', 'DCGI', 'CDSCO', 'approval', 'biotech', 'vaccine', 'therapy',
        'cipla', 'sunpharma', 'reddy', 'lupin', 'aurobindo', 'biocon', 'glenmark'
    ]
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def fetch_rss_news(self, source_name: str, days_back: int = 7) -> List[Dict]:
        """Fetch news from RSS feed"""
        articles = []
        cutoff_date = datetime.now() - timedelta(days=days_back)
        
        source = self.NEWS_SOURCES.get(source_name, {})
        
        for feed_type, feed_url in source.items():
            try:
                feed = feedparser.parse(feed_url)
                
                for entry in feed.entries[:20]:
                    pub_date = None
                    if hasattr(entry, 'published_parsed'):
                        pub_date = datetime(*entry.published_parsed[:6])
                    
                    if pub_date and pub_date < cutoff_date:
                        continue
                    
                    articles.append({
                        'title': entry.get('title', ''),
                        'link': entry.get('link', ''),
                        'summary': entry.get('summary', '')[:300],
                        'published': pub_date.strftime('%Y-%m-%d %H:%M') if pub_date else 'Unknown',
                        'source': source_name
                    })
            except:
                pass
        
        return articles
    
    def fetch_all_pharma_news(self, days_back: int = 7) -> List[Dict]:
        """Fetch and filter pharma news"""
        all_articles = []
        
        for source_name in self.NEWS_SOURCES:
            articles = self.fetch_rss_news(source_name, days_back)
            all_articles.extend(articles)
        
        # Filter pharma-related
        pharma_articles = []
        for article in all_articles:
            text = (article['title'] + ' ' + article.get('summary', '')).lower()
            if any(kw in text for kw in self.PHARMA_KEYWORDS):
                pharma_articles.append(article)
        
        # Sort by date (newest first)
        pharma_articles.sort(key=lambda x: x['published'], reverse=True)
        
        return pharma_articles
    
    def fetch_news_for_company(self, fid: int, ticker: str, days_back: int = 30) -> List[Dict]:
        """Fetch company-specific news"""
        all_news = self.fetch_all_pharma_news(days_back)
        
        # Company keywords
        company_map = {
            114: ['cipla'],
            815: ['reddy', 'drreddy'],
            3026: ['lupin'],
            4325: ['sun pharma', 'sunpharma'],
            4666: ['aurobindo'],
            14801: ['biocon'],
            20600: ['glenmark']
        }
        
        keywords = company_map.get(fid, [ticker.lower().replace('.ns', '')])
        
        company_news = []
        for article in all_news:
            text = (article['title'] + ' ' + article.get('summary', '')).lower()
            if any(kw in text for kw in keywords):
                company_news.append(article)
        
        return company_news

