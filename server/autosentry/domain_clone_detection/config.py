### 2. server/domain_clone_detection/config.py

"""
Configuration file for Domain Clone Detection Module
"""

import os
from typing import Dict, Any

class DomainCloneConfig:
    """Configuration class for domain clone detection settings"""
    
    # DNS and network settings
    DNS_TIMEOUT = int(os.getenv('DOMAIN_CLONE_DNS_TIMEOUT', 3))
    MAX_CONCURRENT_CHECKS = int(os.getenv('DOMAIN_CLONE_MAX_CONCURRENT', 50))
    REQUEST_TIMEOUT = int(os.getenv('DOMAIN_CLONE_REQUEST_TIMEOUT', 10))
    MAX_RESULTS_PER_SCAN = int(os.getenv('DOMAIN_CLONE_MAX_RESULTS', 10))
    
    # User agent for any HTTP requests
    USER_AGENT = os.getenv('DOMAIN_CLONE_USER_AGENT', 'AutoSentry-DomainCloneDetector/1.0')
    
    # Detection algorithm settings
    MAX_VARIATIONS_TO_CHECK = int(os.getenv('DOMAIN_CLONE_MAX_VARIATIONS', 200))
    MIN_SIMILARITY_SCORE = float(os.getenv('DOMAIN_CLONE_MIN_SIMILARITY', 0.5))
    
    # Character substitution limits
    MAX_TYPO_VARIATIONS_PER_CHAR = int(os.getenv('DOMAIN_CLONE_MAX_TYPO_VARS', 4))
    MAX_HOMOGRAPH_VARIATIONS_PER_CHAR = int(os.getenv('DOMAIN_CLONE_MAX_HOMOGRAPH_VARS', 2))
    
    # Domain generation settings
    ENABLE_TYPOSQUATTING = os.getenv('DOMAIN_CLONE_ENABLE_TYPOSQUATTING', 'true').lower() == 'true'
    ENABLE_HOMOGRAPH_ATTACKS = os.getenv('DOMAIN_CLONE_ENABLE_HOMOGRAPHS', 'true').lower() == 'true'
    ENABLE_TLD_VARIATIONS = os.getenv('DOMAIN_CLONE_ENABLE_TLD_VARS', 'true').lower() == 'true'
    
    # Common TLDs to check for variations
    COMMON_TLDS = [
        'com', 'net', 'org', 'info', 'biz', 'co', 'io', 'me', 'tv', 
        'cc', 'ws', 'mobi', 'name', 'pro', 'travel', 'museum'
    ]
    
    # Whois lookup settings
    ENABLE_WHOIS_LOOKUP = os.getenv('DOMAIN_CLONE_ENABLE_WHOIS', 'true').lower() == 'true'
    WHOIS_TIMEOUT = int(os.getenv('DOMAIN_CLONE_WHOIS_TIMEOUT', 5))
    
    # Logging settings
    LOG_LEVEL = os.getenv('DOMAIN_CLONE_LOG_LEVEL', 'INFO')
    
    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return {
            'dns_timeout': cls.DNS_TIMEOUT,
            'max_concurrent_checks': cls.MAX_CONCURRENT_CHECKS,
            'request_timeout': cls.REQUEST_TIMEOUT,
            'max_results_per_scan': cls.MAX_RESULTS_PER_SCAN,
            'user_agent': cls.USER_AGENT,
            'max_variations_to_check': cls.MAX_VARIATIONS_TO_CHECK,
            'min_similarity_score': cls.MIN_SIMILARITY_SCORE,
            'detection_settings': {
                'enable_typosquatting': cls.ENABLE_TYPOSQUATTING,
                'enable_homograph_attacks': cls.ENABLE_HOMOGRAPH_ATTACKS,
                'enable_tld_variations': cls.ENABLE_TLD_VARIATIONS
            },
            'common_tlds': cls.COMMON_TLDS,
            'whois_settings': {
                'enable_whois_lookup': cls.ENABLE_WHOIS_LOOKUP,
                'whois_timeout': cls.WHOIS_TIMEOUT
            },
            'log_level': cls.LOG_LEVEL
        }
