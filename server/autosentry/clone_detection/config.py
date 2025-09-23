## 4. server/clone_detection/config.py

"""
Configuration file for Clone Detection Module
"""

import os
from typing import Dict, Any

class CloneDetectionConfig:
    """Configuration class for clone detection settings"""
    
    # Crawling settings
    MAX_CONCURRENT_REQUESTS = int(os.getenv('CLONE_DETECTION_MAX_CONCURRENT', 10))
    REQUEST_TIMEOUT = int(os.getenv('CLONE_DETECTION_TIMEOUT', 30))
    MAX_RESULTS_PER_SCAN = int(os.getenv('CLONE_DETECTION_MAX_RESULTS', 10))
    
    # User agent for web requests
    USER_AGENT = os.getenv('CLONE_DETECTION_USER_AGENT', 'AutoSentry-CloneDetector/1.0')
    
    # Similarity thresholds
    MIN_CLONE_SCORE = float(os.getenv('CLONE_DETECTION_MIN_SCORE', 0.3))
    CONTENT_SIMILARITY_WEIGHT = float(os.getenv('CLONE_DETECTION_CONTENT_WEIGHT', 0.4))
    TITLE_SIMILARITY_WEIGHT = float(os.getenv('CLONE_DETECTION_TITLE_WEIGHT', 0.3))
    VISUAL_SIMILARITY_WEIGHT = float(os.getenv('CLONE_DETECTION_VISUAL_WEIGHT', 0.3))
    
    # Domain variation settings
    MAX_DOMAIN_VARIATIONS = int(os.getenv('CLONE_DETECTION_MAX_VARIATIONS', 20))
    
    # Logging settings
    LOG_LEVEL = os.getenv('CLONE_DETECTION_LOG_LEVEL', 'INFO')
    
    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return {
            'max_concurrent_requests': cls.MAX_CONCURRENT_REQUESTS,
            'request_timeout': cls.REQUEST_TIMEOUT,
            'max_results_per_scan': cls.MAX_RESULTS_PER_SCAN,
            'user_agent': cls.USER_AGENT,
            'min_clone_score': cls.MIN_CLONE_SCORE,
            'similarity_weights': {
                'content': cls.CONTENT_SIMILARITY_WEIGHT,
                'title': cls.TITLE_SIMILARITY_WEIGHT,
                'visual': cls.VISUAL_SIMILARITY_WEIGHT
            },
            'max_domain_variations': cls.MAX_DOMAIN_VARIATIONS,
            'log_level': cls.LOG_LEVEL
        }