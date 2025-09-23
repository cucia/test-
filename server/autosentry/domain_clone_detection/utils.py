### 3. server/domain_clone_detection/utils.py

"""
Utility functions for Domain Clone Detection Module
"""

import re
from typing import List, Dict, Set, Optional

def normalize_domain(domain: str) -> str:
    """Normalize domain name by removing protocol, www, and trailing components"""
    domain = domain.lower().strip()
    
    # Remove protocol
    domain = re.sub(r'^https?://', '', domain)
    
    # Remove www prefix
    domain = re.sub(r'^www\.', '', domain)
    
    # Remove trailing slash and path
    domain = domain.split('/')[0]
    
    # Remove port if present
    domain = domain.split(':')[0]
    
    return domain

def is_valid_domain_format(domain: str) -> bool:
    """Validate if a string matches basic domain format"""
    if not domain or len(domain) > 253:
        return False
    
    # Basic domain regex pattern
    pattern = r'^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)*[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?$'
    
    return bool(re.match(pattern, domain))

def extract_domain_components(domain: str) -> Dict[str, str]:
    """Extract domain components (subdomain, name, TLD)"""
    parts = domain.split('.')
    
    if len(parts) < 2:
        return {
            'subdomain': '',
            'name': domain,
            'tld': '',
            'full_domain': domain
        }
    
    # For domains like subdomain.example.com
    if len(parts) > 2:
        return {
            'subdomain': '.'.join(parts[:-2]),
            'name': parts[-2],
            'tld': parts[-1],
            'full_domain': '.'.join(parts[-2:])
        }
    else:
        # For domains like example.com
        return {
            'subdomain': '',
            'name': parts[0],
            'tld': parts[1],
            'full_domain': domain
        }

def get_keyboard_adjacent_chars() -> Dict[str, List[str]]:
    """Get keyboard-adjacent characters for typosquatting"""
    return {
        'q': ['w', '1', '2'],
        'w': ['q', 'e', '2', '3'],
        'e': ['w', 'r', '3', '4'],
        'r': ['e', 't', '4', '5'],
        't': ['r', 'y', '5', '6'],
        'y': ['t', 'u', '6', '7'],
        'u': ['y', 'i', '7', '8'],
        'i': ['u', 'o', '8', '9'],
        'o': ['i', 'p', '9', '0'],
        'p': ['o', '0'],
        'a': ['s', 'z'],
        's': ['a', 'd', 'z', 'x'],
        'd': ['s', 'f', 'x', 'c'],
        'f': ['d', 'g', 'c', 'v'],
        'g': ['f', 'h', 'v', 'b'],
        'h': ['g', 'j', 'b', 'n'],
        'j': ['h', 'k', 'n', 'm'],
        'k': ['j', 'l', 'm'],
        'l': ['k'],
        'z': ['a', 's', 'x'],
        'x': ['z', 's', 'd', 'c'],
        'c': ['x', 'd', 'f', 'v'],
        'v': ['c', 'f', 'g', 'b'],
        'b': ['v', 'g', 'h', 'n'],
        'n': ['b', 'h', 'j', 'm'],
        'm': ['n', 'j', 'k']
    }

def calculate_domain_similarity(domain1: str, domain2: str) -> float:
    """Calculate similarity between two domain names"""
    # Simple Levenshtein distance implementation
    def levenshtein_distance(s1: str, s2: str) -> int:
        if len(s1) < len(s2):
            return levenshtein_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]
    
    # Normalize domains
    d1 = normalize_domain(domain1)
    d2 = normalize_domain(domain2)
    
    distance = levenshtein_distance(d1, d2)
    max_len = max(len(d1), len(d2))
    
    # Convert to similarity score (0-1)
    return 1 - (distance / max_len) if max_len > 0 else 0

def format_domain_report(domains: List[Dict]) -> str:
    """Format domain list into readable report"""
    if not domains:
        return "No clone domains found."
    
    report = f"Found {len(domains)} potential clone domains:\n\n"
    
    for i, domain_info in enumerate(domains, 1):
        domain = domain_info.get('domain', 'Unknown')
        score = domain_info.get('similarity_score', 0)
        registrar = domain_info.get('registrar', 'Unknown')
        
        report += f"{i}. {domain}\n"
        report += f"   Similarity Score: {score:.3f}\n"
        report += f"   Registrar: {registrar}\n\n"
    
    return report