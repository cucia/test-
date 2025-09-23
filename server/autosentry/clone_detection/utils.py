## 5. server/clone_detection/utils.py

"""
Utility functions for Clone Detection Module
"""

import re
import urllib.parse
from typing import List, Dict, Optional
import tld

def normalize_domain(domain: str) -> str:
    """Normalize domain name by removing protocol, www, and trailing slashes"""
    domain = domain.lower().strip()
    
    # Remove protocol
    domain = re.sub(r'^https?://', '', domain)
    
    # Remove www prefix
    domain = re.sub(r'^www\\.', '', domain)
    
    # Remove trailing slash and path
    domain = domain.split('/')[0]
    
    return domain

def extract_domain_info(domain: str) -> Dict[str, str]:
    """Extract domain parts (subdomain, domain, TLD)"""
    try:
        domain_obj = tld.get_tld(f"http://{domain}", as_object=True)
        return {
            'subdomain': domain_obj.subdomain or '',
            'domain': domain_obj.domain,
            'suffix': domain_obj.suffix,
            'full_domain': domain_obj.fld
        }
    except:
        # Fallback parsing
        parts = domain.split('.')
        if len(parts) >= 2:
            return {
                'subdomain': '.'.join(parts[:-2]) if len(parts) > 2 else '',
                'domain': parts[-2],
                'suffix': parts[-1],
                'full_domain': '.'.join(parts[-2:])
            }
        return {'subdomain': '', 'domain': domain, 'suffix': '', 'full_domain': domain}

def is_valid_domain(domain: str) -> bool:
    """Validate if a string is a valid domain name"""
    if not domain or len(domain) > 253:
        return False
    
    # Basic domain regex
    pattern = r'^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)*[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?$'
    
    return bool(re.match(pattern, domain))

def generate_typosquatting_variations(domain: str) -> List[str]:
    """Generate typosquatting variations of a domain"""
    variations = []
    domain_info = extract_domain_info(domain)
    base_domain = domain_info['domain']
    suffix = domain_info['suffix']
    
    # Character substitution variations
    char_substitutions = {
        'a': ['e', 'o', '@'], 'e': ['a', '3'], 'i': ['1', 'l'], 'o': ['0', 'a'],
        'u': ['v'], 'v': ['u'], 'w': ['vv'], 'm': ['n'], 'n': ['m'],
        'l': ['1', 'i'], 'g': ['q'], 'q': ['g'], 'c': ['k'], 'k': ['c']
    }
    
    for i, char in enumerate(base_domain):
        if char in char_substitutions:
            for sub_char in char_substitutions[char]:
                new_domain = base_domain[:i] + sub_char + base_domain[i+1:]
                variations.append(f"{new_domain}.{suffix}")
    
    # Addition variations
    variations.extend([
        f"{base_domain}s.{suffix}",
        f"{base_domain}1.{suffix}",
        f"{base_domain}-official.{suffix}",
        f"secure-{base_domain}.{suffix}",
        f"{base_domain}-secure.{suffix}"
    ])
    
    # TLD variations
    common_tlds = ['com', 'net', 'org', 'info', 'biz']
    for tld_var in common_tlds:
        if tld_var != suffix:
            variations.append(f"{base_domain}.{tld_var}")
    
    return list(set(variations))

def calculate_domain_similarity(domain1: str, domain2: str) -> float:
    """Calculate similarity between two domain names"""
    import difflib
    
    # Normalize domains
    d1 = normalize_domain(domain1)
    d2 = normalize_domain(domain2)
    
    # Calculate string similarity
    return difflib.SequenceMatcher(None, d1, d2).ratio()

def extract_keywords_from_content(content: str) -> List[str]:
    """Extract relevant keywords from HTML content"""
    from bs4 import BeautifulSoup
    import re
    
    soup = BeautifulSoup(content, 'html.parser')
    
    # Extract text content
    text = soup.get_text().lower()
    
    # Remove extra whitespace and split into words
    words = re.findall(r'\\b\\w{3,}\\b', text)
    
    # Filter common words
    stop_words = {'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'had', 'her', 'was', 'one', 'our', 'out', 'day', 'get', 'has', 'him', 'his', 'how', 'its', 'may', 'new', 'now', 'old', 'see', 'two', 'who', 'boy', 'did', 'man', 'way', 'she', 'they', 'each', 'make', 'most', 'over', 'said', 'some', 'time', 'very', 'what', 'with', 'have', 'from', 'this', 'that', 'will', 'been', 'good', 'much', 'more', 'well', 'come'}
    
    # Filter and count word frequency
    word_count = {}
    for word in words:
        if word not in stop_words and len(word) >= 3:
            word_count[word] = word_count.get(word, 0) + 1
    
    # Return most frequent words
    sorted_words = sorted(word_count.items(), key=lambda x: x[1], reverse=True)
    return [word for word, count in sorted_words[:20]]