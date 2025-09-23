"""
Domain Clone Detection Module for Auto Sentry Django
A specialized module for detecting similar domain names that could be used for phishing or impersonation.
"""

from .main_detection import DomainCloneDetector, scan_for_domain_clones

__version__ = "1.0.0"
__author__ = "Auto Sentry Team"
__description__ = "Domain clone detection focusing on typosquatting and homograph attacks"

# Export main classes and functions
__all__ = [
    'DomainCloneDetector',
    'scan_for_domain_clones',
]

default_app_config = 'domain_clone_detection.apps.DomainCloneDetectionConfig'
