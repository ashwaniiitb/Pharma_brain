"""
Pharma-Specific Intelligence Module
Regulatory tracking, drug launches, patent expiry, FDA actions
"""

import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import re


class PharmaIntelligence:
    """
    Domain-specific intelligence for pharma sector
    - FDA/CDSCO approval tracking
    - Patent expiry calendar
    - Drug launch monitoring
    - Regulatory action tracking
    - API/Import intelligence
    """
    
    # FDA warning letter indicators
    WARNING_LETTER_KEYWORDS = [
        'warning letter', 'import alert', 'form 483', 'inspection failure',
        'cgmp violation', 'data integrity', 'non-compliance', 'regulatory action'
    ]
    
    # Drug approval keywords
    APPROVAL_KEYWORDS = [
        'approved', 'granted', 'cleared', 'authorized', 'nda approved',
        'anda approved', 'tentative approval', 'final approval'
    ]
    
    # Major therapeutic areas for pharma
    THERAPEUTIC_AREAS = {
        'CARDIO': ['cardiovascular', 'cardiac', 'heart', 'hypertension', 'cholesterol'],
        'CNS': ['cns', 'neurology', 'psychiatry', 'antidepressant', 'alzheimer', 'parkinson'],
        'DIABETES': ['diabetes', 'insulin', 'glucose', 'antidiabetic'],
        'ONCOLOGY': ['oncology', 'cancer', 'chemotherapy', 'tumor'],
        'ANTI_INFECTIVE': ['antibiotic', 'antiviral', 'antimicrobial', 'infection'],
        'RESPIRATORY': ['respiratory', 'asthma', 'copd', 'inhaler'],
        'GI': ['gastro', 'digestive', 'ulcer', 'acid reflux'],
        'PAIN': ['analgesic', 'pain', 'opioid', 'nsaid']
    }
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def check_fda_approvals(self, company_name: str, months_back: int = 6) -> Dict:
        """
        Check for recent FDA approvals
        In production: Use FDA API or scrape FDA website
        """
        # FDA Drugs@FDA database endpoint (example structure)
        # https://api.fda.gov/drug/drugsfda.json
        
        approvals = {
            'company': company_name,
            'period': f'Last {months_back} months',
            'approvals': [],
            'tentative_approvals': [],
            'approval_score': 0.0
        }
        
        # Simulated approval check
        # In production, query actual FDA API
        
        # Example: Check against known approval patterns
        approval_count = 0
        tentative_count = 0
        
        # Score calculation
        approval_score = (approval_count * 1.0 + tentative_count * 0.5)
        approvals['approval_score'] = min(approval_score / 10, 1.0)  # Normalize
        
        return approvals
    
    def check_warning_letters(self, company_name: str) -> Dict:
        """
        Check for FDA warning letters or regulatory actions
        High negative impact
        """
        # In production: Parse FDA warning letters page
        # https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/warning-letters
        
        warning_status = {
            'company': company_name,
            'has_warning': False,
            'warning_count': 0,
            'latest_warning_date': None,
            'warning_details': [],
            'risk_score': 0.0
        }
        
        # Example structure (would parse from actual FDA data)
        # If company has warning letters in last 12 months = HIGH RISK
        
        return warning_status
    
    def get_patent_expiry_calendar(self, company_name: str) -> List[Dict]:
        """
        Track patent expiries (major revenue impact)
        In production: Use patent databases (USPTO, DrugPatentWatch)
        """
        patent_calendar = []
        
        # Example patent data structure
        # In production: Query patent databases
        
        # Patent expiry is CRITICAL for pharma stocks
        # Generic competition can erode 80%+ of revenue
        
        return patent_calendar
    
    def analyze_therapeutic_portfolio(self, company_name: str, clinical_trials: List[Dict]) -> Dict:
        """
        Analyze company's therapeutic area focus
        Helps understand diversification and market positioning
        """
        area_counts = {area: 0 for area in self.THERAPEUTIC_AREAS}
        
        # Count trials by therapeutic area
        for trial in clinical_trials:
            trial_text = str(trial).lower()
            for area, keywords in self.THERAPEUTIC_AREAS.items():
                if any(kw in trial_text for kw in keywords):
                    area_counts[area] += 1
        
        # Calculate diversification
        total_trials = sum(area_counts.values())
        if total_trials > 0:
            diversification_score = len([c for c in area_counts.values() if c > 0]) / len(self.THERAPEUTIC_AREAS)
        else:
            diversification_score = 0
        
        # Identify focus areas (>30% of trials)
        focus_areas = [area for area, count in area_counts.items() 
                      if total_trials > 0 and count / total_trials > 0.3]
        
        return {
            'area_distribution': area_counts,
            'diversification_score': round(diversification_score, 3),
            'focus_areas': focus_areas,
            'total_trials': total_trials,
            'specialization': 'HIGH' if len(focus_areas) <= 2 else 'MODERATE' if len(focus_areas) <= 4 else 'DIVERSIFIED'
        }
    
    def get_drug_launch_intelligence(self, fid: int, months_back: int = 12) -> Dict:
        """
        Track new drug launches (revenue drivers)
        Sources: Company press releases, pharma publications
        """
        launches = {
            'fid': fid,
            'period': f'Last {months_back} months',
            'product_launches': [],
            'launch_count': 0,
            'launch_score': 0.0
        }
        
        # In production: Parse from:
        # - Company websites
        # - PharmaBiz
        # - BSE/NSE announcements
        # - Press releases
        
        # Each launch = growth signal
        # More launches = higher growth potential
        
        return launches
    
    def check_regulatory_compliance_score(self, fid: int) -> Dict:
        """
        Comprehensive regulatory compliance assessment
        Combines: FDA inspections, warning letters, import alerts, recalls
        """
        compliance = {
            'fid': fid,
            'compliance_score': 0.85,  # 0 (bad) to 1 (excellent)
            'risk_factors': [],
            'positive_factors': [],
            'overall_risk': 'LOW'
        }
        
        # Factors to check:
        # - Recent FDA inspections (Form 483 observations)
        # - Warning letters (last 2 years)
        # - Import alerts
        # - Product recalls
        # - CGMP compliance history
        
        # In production: Parse from FDA databases
        
        return compliance
    
    def get_api_sourcing_intelligence(self, fid: int) -> Dict:
        """
        Active Pharmaceutical Ingredient (API) sourcing analysis
        Important for: Supply chain risk, margin analysis, China dependence
        """
        sourcing = {
            'fid': fid,
            'china_dependence': 'UNKNOWN',  # HIGH/MEDIUM/LOW
            'backward_integration': 'UNKNOWN',  # % of APIs made in-house
            'supply_chain_risk': 'MEDIUM',
            'competitive_advantage': 'NONE'
        }
        
        # In production: Analyze from:
        # - Import data (Zauba, DGFT)
        # - Company annual reports
        # - Manufacturing facility data
        
        # Companies with in-house API = better margins + supply security
        
        return sourcing
    
    def calculate_pharma_intelligence_score(self, fid: int, company_name: str, 
                                           clinical_data: Dict) -> Dict:
        """
        Comprehensive pharma-specific intelligence score
        Combines all alternate data sources
        """
        # Get all intelligence
        fda_approvals = self.check_fda_approvals(company_name)
        warning_status = self.check_warning_letters(company_name)
        compliance = self.check_regulatory_compliance_score(fid)
        launches = self.get_drug_launch_intelligence(fid)
        
        # Scoring components
        scores = {
            'approval_momentum': fda_approvals['approval_score'],
            'regulatory_health': compliance['compliance_score'],
            'growth_pipeline': min(launches['launch_count'] / 10, 1.0),
            'clinical_strength': clinical_data.get('score', 0.0) if clinical_data else 0.0
        }
        
        # Warning letter penalty
        if warning_status['has_warning']:
            scores['regulatory_health'] *= 0.5
        
        # Weighted composite
        weights = {
            'approval_momentum': 0.25,
            'regulatory_health': 0.30,  # Highest weight (most important)
            'growth_pipeline': 0.20,
            'clinical_strength': 0.25
        }
        
        composite_score = sum(scores[k] * weights[k] for k in scores)
        
        return {
            'fid': fid,
            'company': company_name,
            'scores': scores,
            'composite_intelligence_score': round(composite_score, 3),
            'strengths': self._identify_strengths(scores),
            'risks': self._identify_risks(scores, warning_status),
            'recommendation': self._generate_intelligence_recommendation(composite_score, scores)
        }
    
    def _identify_strengths(self, scores: Dict) -> List[str]:
        """Identify company strengths from scores"""
        strengths = []
        
        if scores['approval_momentum'] > 0.6:
            strengths.append('Strong FDA approval momentum')
        if scores['regulatory_health'] > 0.8:
            strengths.append('Excellent regulatory compliance')
        if scores['growth_pipeline'] > 0.5:
            strengths.append('Active product launches')
        if scores['clinical_strength'] > 0.5:
            strengths.append('Robust R&D pipeline')
        
        return strengths if strengths else ['No clear strengths identified']
    
    def _identify_risks(self, scores: Dict, warning_status: Dict) -> List[str]:
        """Identify company risks"""
        risks = []
        
        if warning_status['has_warning']:
            risks.append('⚠️ Active FDA warning letter')
        if scores['regulatory_health'] < 0.5:
            risks.append('⚠️ Regulatory compliance concerns')
        if scores['clinical_strength'] < 0.2:
            risks.append('Weak R&D pipeline')
        if scores['approval_momentum'] < 0.2:
            risks.append('Low approval momentum')
        
        return risks if risks else ['No significant risks identified']
    
    def _generate_intelligence_recommendation(self, composite: float, scores: Dict) -> str:
        """Generate pharma-specific recommendation"""
        if composite > 0.7:
            return 'STRONG_BUY - Excellent pharma fundamentals'
        elif composite > 0.5:
            return 'BUY - Solid pharma positioning'
        elif composite > 0.35:
            return 'HOLD - Average pharma metrics'
        elif composite > 0.2:
            return 'CAUTION - Below-average pharma fundamentals'
        else:
            return 'AVOID - Significant pharma risks'


class QuantitativeNewsSignals:
    """
    Quantitative trading signals from news & alternate data
    """
    
    def __init__(self):
        pass
    
    def calculate_news_momentum(self, articles: List[Dict]) -> Dict:
        """
        News momentum indicator
        Increasing news volume + positive sentiment = bullish
        """
        if len(articles) < 7:
            return {'error': 'Insufficient data'}
        
        # Sort by date
        articles_sorted = sorted(articles, key=lambda x: x.get('published', ''), reverse=True)
        
        # Split into recent vs older
        mid_point = len(articles_sorted) // 2
        recent = articles_sorted[:mid_point]
        older = articles_sorted[mid_point:]
        
        # Compare volume
        volume_change = (len(recent) - len(older)) / max(len(older), 1)
        
        # Compare sentiment (if available)
        recent_sentiment = np.mean([a.get('sentiment', 0) for a in recent])
        older_sentiment = np.mean([a.get('sentiment', 0) for a in older])
        sentiment_change = recent_sentiment - older_sentiment
        
        # Momentum score
        momentum_score = (volume_change * 0.4 + sentiment_change * 0.6)
        
        return {
            'momentum_score': round(momentum_score, 3),
            'volume_change_pct': round(volume_change * 100, 1),
            'sentiment_change': round(sentiment_change, 3),
            'signal': 'BULLISH' if momentum_score > 0.2 else 'BEARISH' if momentum_score < -0.2 else 'NEUTRAL'
        }
    
    def detect_catalyst_events(self, articles: List[Dict]) -> List[Dict]:
        """
        Detect major catalyst events (FDA approvals, M&A, etc.)
        """
        catalysts = []
        
        high_impact_categories = ['REGULATORY', 'M&A', 'CLINICAL', 'RECALL']
        
        for article in articles:
            category = article.get('category', 'GENERAL')
            if category in high_impact_categories:
                catalysts.append({
                    'date': article.get('published'),
                    'category': category,
                    'title': article.get('title'),
                    'expected_impact': 'HIGH',
                    'direction': 'POSITIVE' if article.get('sentiment', 0) > 0 else 'NEGATIVE'
                })
        
        return catalysts
    
    def calculate_information_edge(self, company_news_count: int, sector_avg_news_count: float) -> Dict:
        """
        Information edge = company receiving more/less attention than sector
        High attention = potential inflection point
        """
        if sector_avg_news_count == 0:
            return {'error': 'No sector baseline'}
        
        attention_ratio = company_news_count / sector_avg_news_count
        
        return {
            'attention_ratio': round(attention_ratio, 2),
            'company_news': company_news_count,
            'sector_avg': round(sector_avg_news_count, 1),
            'edge': 'HIGH_ATTENTION' if attention_ratio > 1.5 else 'LOW_ATTENTION' if attention_ratio < 0.5 else 'NORMAL',
            'signal': 'Potential catalyst pending' if attention_ratio > 2.0 else 'Flying under radar' if attention_ratio < 0.3 else 'Normal coverage'
        }


import numpy as np

