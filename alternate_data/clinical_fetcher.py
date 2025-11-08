"""Clinical Trials Data Fetcher - ClinicalTrials.gov API"""

import requests
from datetime import datetime, timedelta
from typing import Dict
import time


class ClinicalFetcher:
    """Fetch REAL clinical trial data from ClinicalTrials.gov"""
    
    COMPANY_MAPPINGS = {
        # Top 10 Large Cap
        4325: ["Sun Pharmaceutical", "Sun Pharma"],
        815: ["Dr. Reddy's Laboratories", "Dr Reddys", "Reddy"],
        114: ["Cipla Ltd", "CIPLA"],
        21188: ["Divi's Laboratories", "Divis Lab"],
        3026: ["Lupin Limited", "LUPIN"],
        3616: ["Torrent Pharmaceuticals", "Torrent Pharma"],
        19299: ["Alkem Laboratories", "Alkem Lab"],
        20600: ["Glenmark Pharmaceuticals", "Glenmark"],
        4666: ["Aurobindo Pharma", "AUROBINDO"],
        20883: ["Zydus", "Cadila", "Zydus Lifesciences"],
        
        # Mid Cap
        38451: ["Mankind Pharma"],
        3617: ["Ipca Laboratories"],
        13504: ["Ajanta Pharma"],
        14801: ["Biocon Limited", "BIOCON"],
        14546: ["Gland Pharma"],
        45955: ["Laurus Labs"],
        40294: ["Alembic Pharmaceuticals"],
        4684: ["Natco Pharma"],
        4464: ["Caplin Point"],
        303: ["J B Chemicals"],
        66197: ["ERIS Lifesciences"],
        8021: ["Wockhardt"],
        
        # MNC Pharma
        90: ["Abbott India"],
        434: ["Pfizer"],
        256: ["Sanofi India"],
        195: ["Glaxosmithkline", "GSK"],
        
        # Small Cap
        12632: ["Granules India"],
        14482: ["FDC Ltd"],
        2975: ["Aarti Drugs"],
        2086: ["Sequent Scientific"],
        12579: ["Indoco Remedies"],
        5031: ["Shilpa Medicare"],
        4916: ["Suven Pharmaceuticals"],
        3285: ["Marksans Pharma"],
        4401: ["Hikal"],
        1973: ["IOL Chemicals"],
        70281: ["Solara Active Pharma"],
        72610: ["Concord Biotech"],
        34531: ["Medplus Health"],
        19816: ["Advanced Enzyme"],
        632: ["Alembic Ltd"]
    }
    
    def __init__(self):
        self.api_base = "https://clinicaltrials.gov/api/v2/studies"
    
    def fetch_trials(self, company_name: str) -> list:
        """Fetch trials from API"""
        try:
            params = {
                "query.term": f'AREA[LeadSponsorName]{company_name}',
                "format": "json",
                "pageSize": 100
            }
            
            response = requests.get(self.api_base, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('studies', [])
            return []
        except:
            return []
    
    def calculate_clinical_signal(self, fid: int, months_back: int = 6) -> Dict:
        """Calculate clinical signal for pharma stock"""
        
        if fid not in self.COMPANY_MAPPINGS:
            return {'score': 0.0, 'confidence': 0.0, 'trials_count': 0, 
                    'active_trials': 0, 'completed_phase3': 0, 'terminated_trials': 0,
                    'details': 'No mapping'}
        
        all_trials = []
        for name in self.COMPANY_MAPPINGS[fid]:
            trials = self.fetch_trials(name)
            all_trials.extend(trials)
            time.sleep(0.5)
        
        # Parse trials
        phase3_completed = 0
        active_trials = 0
        terminated = 0
        
        for study in all_trials:
            protocol = study.get('protocolSection', {})
            status_mod = protocol.get('statusModule', {})
            design_mod = protocol.get('designModule', {})
            
            status = status_mod.get('overallStatus', '')
            phases = design_mod.get('phases', [])
            
            if 'PHASE3' in phases and status == 'COMPLETED':
                phase3_completed += 1
            
            if status in ['RECRUITING', 'ACTIVE_NOT_RECRUITING', 'ENROLLING_BY_INVITATION']:
                active_trials += 1
            
            if status in ['TERMINATED', 'WITHDRAWN', 'SUSPENDED']:
                terminated += 1
        
        # Scoring
        score = 0
        details = []
        
        if phase3_completed > 0:
            phase3_score = min(phase3_completed / 20, 0.6)
            score += phase3_score
            details.append(f"{phase3_completed} Phase 3 completed")
        
        if active_trials > 10:
            score += 0.3
            details.append(f"{active_trials} active")
        elif active_trials > 5:
            score += 0.2
        elif active_trials > 0:
            score += 0.1
        
        if len(all_trials) > 50:
            score += 0.2
        elif len(all_trials) > 20:
            score += 0.1
        
        if terminated > 0:
            score -= min(terminated * 0.05, 0.3)
        
        score = np.clip(score, -1, 1)
        confidence = min(len(all_trials) / 30, 1.0)
        
        return {
            'score': round(score, 3),
            'confidence': round(confidence, 3),
            'trials_count': len(all_trials),
            'active_trials': active_trials,
            'completed_phase3': phase3_completed,
            'terminated_trials': terminated,
            'details': '; '.join(details) if details else 'No activity'
        }


import numpy as np

