"""
Domain Clone Detection Module for Auto Sentry
Crawls the internet for similar domain names with character variations, typos, and homographs.
Focuses on domain-level detection rather than content analysis.
"""

import asyncio
import aiohttp
import json
import re
import dns.resolver
import whois
from typing import List, Dict, Set, Optional
from datetime import datetime
import logging
from concurrent.futures import ThreadPoolExecutor
import itertools

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DomainCloneDetector:
    """Main class for detecting similar domain names"""
    
    def __init__(self, target_domain: str, max_results: int = 10):
        self.target_domain = target_domain.lower().strip()
        self.max_results = max_results
        self.session = None
        
    async def __aenter__(self):
        """Async context manager entry"""
        connector = aiohttp.TCPConnector(limit=50, limit_per_host=10)
        timeout = aiohttp.ClientTimeout(total=10)
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=timeout,
            headers={'User-Agent': 'AutoSentry-DomainCloneDetector/1.0'}
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    def parse_domain(self, domain: str) -> Dict[str, str]:
        """Parse domain into components"""
        parts = domain.split('.')
        if len(parts) >= 2:
            return {
                'subdomain': '.'.join(parts[:-2]) if len(parts) > 2 else '',
                'name': parts[-2],
                'tld': parts[-1],
                'full_domain': '.'.join(parts[-2:])
            }
        return {'subdomain': '', 'name': domain, 'tld': '', 'full_domain': domain}
    
    def generate_typosquatting_variations(self) -> Set[str]:
        """Generate typosquatting variations of the target domain"""
        domain_parts = self.parse_domain(self.target_domain)
        domain_name = domain_parts['name']
        tld = domain_parts['tld']
        variations = set()
        
        # Character substitution (homographs and common typos)
        char_substitutions = {
            'a': ['e', 'o', 'q', '@'],
            'e': ['a', '3', 'c'],
            'i': ['1', 'l', 'j', '!'],
            'o': ['0', 'a', 'u'],
            'u': ['v', 'n'],
            'v': ['u', 'w'],
            'w': ['vv', 'm'],
            'm': ['n', 'rn'],
            'n': ['m', 'r'],
            'l': ['1', 'i', 't'],
            'g': ['q', '9'],
            'q': ['g', 'o'],
            'c': ['e', 'o'],
            'k': ['c', 'x'],
            's': ['5', 'z'],
            'z': ['s', '2'],
            'b': ['d', '6'],
            'd': ['b', 'o'],
            'p': ['q', 'b'],
            'r': ['n', 'f'],
            'f': ['t', 'r'],
            't': ['f', 'l'],
            'h': ['n', 'b'],
            'j': ['i', 'l'],
            'x': ['k', 's'],
            'y': ['v', 'u']
        }
        
        # Single character substitution
        for i, char in enumerate(domain_name):
            if char in char_substitutions:
                for substitute in char_substitutions[char]:
                    new_name = domain_name[:i] + substitute + domain_name[i+1:]
                    variations.add(f"{new_name}.{tld}")
        
        # Character insertion (add one character)
        common_chars = 'abcdefghijklmnopqrstuvwxyz0123456789-'
        for i in range(len(domain_name) + 1):
            for char in common_chars[:10]:  # Limit to first 10 for performance
                new_name = domain_name[:i] + char + domain_name[i:]
                if len(new_name) <= 63:  # Domain name length limit
                    variations.add(f"{new_name}.{tld}")
        
        # Character deletion (remove one character)
        for i in range(len(domain_name)):
            new_name = domain_name[:i] + domain_name[i+1:]
            if len(new_name) >= 2:  # Keep minimum length
                variations.add(f"{new_name}.{tld}")
        
        # Character swapping (transpose adjacent characters)
        for i in range(len(domain_name) - 1):
            chars = list(domain_name)
            chars[i], chars[i+1] = chars[i+1], chars[i]
            new_name = ''.join(chars)
            variations.add(f"{new_name}.{tld}")
        
        # Common prefixes and suffixes
        prefixes = ['www-', 'secure-', 'official-', 'my-', 'the-']
        suffixes = ['-official', '-secure', '-login', '-account', '-service', 's', '1', '2']
        
        for prefix in prefixes:
            variations.add(f"{prefix}{domain_name}.{tld}")
        
        for suffix in suffixes:
            variations.add(f"{domain_name}{suffix}.{tld}")
        
        # TLD variations
        common_tlds = ['com', 'net', 'org', 'info', 'biz', 'co', 'io', 'me', 'tv']
        for alt_tld in common_tlds:
            if alt_tld != tld:
                variations.add(f"{domain_name}.{alt_tld}")
        
        # Remove original domain and limit results
        variations.discard(self.target_domain)
        return variations
    
    def generate_homograph_variations(self) -> Set[str]:
        """Generate homograph attack variations using similar-looking characters"""
        domain_parts = self.parse_domain(self.target_domain)
        domain_name = domain_parts['name']
        tld = domain_parts['tld']
        variations = set()
        
        # Unicode homograph substitutions
        homographs = {
            'a': ['а', 'ɑ', 'α'],  # Cyrillic a, Latin alpha, Greek alpha
            'e': ['е', 'ε'],       # Cyrillic e, Greek epsilon  
            'o': ['о', 'ο', '0'],  # Cyrillic o, Greek omicron, zero
            'p': ['р', 'ρ'],       # Cyrillic p, Greek rho
            'c': ['с', 'ϲ'],       # Cyrillic c, Greek lunate sigma
            'y': ['у', 'γ'],       # Cyrillic u, Greek gamma
            'x': ['х', 'χ'],       # Cyrillic h, Greek chi
            'i': ['і', 'ι'],       # Cyrillic i, Greek iota
            'j': ['ј'],            # Cyrillic j
            'n': ['п'],            # Cyrillic p (looks like n)
            'h': ['һ'],            # Cyrillic h
            'm': ['м'],            # Cyrillic m
            'k': ['к'],            # Cyrillic k
            't': ['т'],            # Cyrillic t
            'b': ['б'],            # Cyrillic b
            'g': ['ց'],            # Armenian g
        }
        
        # Generate homograph variations (limit to prevent explosion)
        for i, char in enumerate(domain_name[:6]):  # Limit to first 6 chars
            if char in homographs:
                for homograph in homographs[char][:2]:  # Limit to 2 variations per char
                    new_name = domain_name[:i] + homograph + domain_name[i+1:]
                    variations.add(f"{new_name}.{tld}")
        
        return variations
    
    async def check_domain_exists(self, domain: str) -> bool:
        """Check if domain exists via DNS resolution"""
        try:
            # Try DNS resolution
            resolver = dns.resolver.Resolver()
            resolver.timeout = 3
            resolver.lifetime = 3
            
            # Check for A records
            try:
                resolver.resolve(domain, 'A')
                return True
            except:
                # Check for MX records as backup
                try:
                    resolver.resolve(domain, 'MX')
                    return True
                except:
                    return False
        except Exception as e:
            logger.debug(f"DNS check failed for {domain}: {e}")
            return False
    
    async def get_whois_info(self, domain: str) -> Optional[Dict]:
        """Get WHOIS information for domain"""
        try:
            def whois_lookup():
                try:
                    w = whois.whois(domain)
                    return {
                        'registrar': getattr(w, 'registrar', 'Unknown'),
                        'creation_date': str(getattr(w, 'creation_date', 'Unknown')),
                        'expiration_date': str(getattr(w, 'expiration_date', 'Unknown')),
                        'status': getattr(w, 'status', 'Unknown')
                    }
                except:
                    return None
            
            # Run WHOIS lookup in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            with ThreadPoolExecutor(max_workers=2) as executor:
                whois_info = await loop.run_in_executor(executor, whois_lookup)
                return whois_info
        except Exception as e:
            logger.debug(f"WHOIS lookup failed for {domain}: {e}")
            return None
    
    def calculate_similarity_score(self, domain1: str, domain2: str) -> float:
        """Calculate similarity score between two domains"""
        # Levenshtein distance-based similarity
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
        
        # Extract domain names without TLD for comparison
        name1 = self.parse_domain(domain1)['name']
        name2 = self.parse_domain(domain2)['name']
        
        distance = levenshtein_distance(name1, name2)
        max_len = max(len(name1), len(name2))
        
        # Convert to similarity score (0-1)
        similarity = 1 - (distance / max_len) if max_len > 0 else 0
        return similarity
    
    async def analyze_domain(self, domain: str) -> Optional[Dict]:
        """Analyze a potential clone domain"""
        exists = await self.check_domain_exists(domain)
        if not exists:
            return None
        
        similarity_score = self.calculate_similarity_score(self.target_domain, domain)
        
        # Get WHOIS info (optional, may be slow)
        whois_info = await self.get_whois_info(domain)
        
        return {
            'domain': domain,
            'similarity_score': round(similarity_score, 3),
            'whois_info': whois_info,
            'detection_timestamp': datetime.now().isoformat()
        }
    
    async def detect_clone_domains(self) -> List[Dict]:
        """Main method to detect clone domains"""
        logger.info(f"Starting domain clone detection for: {self.target_domain}")
        
        # Generate all variations
        typosquatting_vars = self.generate_typosquatting_variations()
        homograph_vars = self.generate_homograph_variations()
        
        all_variations = typosquatting_vars.union(homograph_vars)
        logger.info(f"Generated {len(all_variations)} domain variations")
        
        # Limit variations for performance (take highest priority ones)
        limited_variations = list(all_variations)[:200]  # Limit to 200 for performance
        
        # Check domains concurrently
        tasks = [self.analyze_domain(domain) for domain in limited_variations]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter and sort results
        valid_clones = []
        for result in results:
            if isinstance(result, dict) and result is not None:
                valid_clones.append(result)
        
        # Sort by similarity score (highest first)
        valid_clones.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        # Return top results
        return valid_clones[:self.max_results]
    
    def generate_report(self, clone_domains: List[Dict]) -> Dict:
        """Generate final JSON report"""
        return {
            'target_domain': self.target_domain,
            'scan_timestamp': datetime.now().isoformat(),
            'total_clones_found': len(clone_domains),
            'clone_domains': [
                {
                    'domain': clone['domain'],
                    'similarity_score': clone['similarity_score'],
                    'detection_timestamp': clone['detection_timestamp'],
                    'registrar': clone['whois_info']['registrar'] if clone['whois_info'] else 'Unknown'
                }
                for clone in clone_domains
            ]
        }

# Main API function
async def scan_for_domain_clones(domain: str, max_results: int = 10) -> Dict:
    """Main API function to scan for domain clones"""
    async with DomainCloneDetector(domain, max_results) as detector:
        clone_domains = await detector.detect_clone_domains()
        return detector.generate_report(clone_domains)

# CLI function for testing
async def main():
    """Main function for CLI testing"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python domain_clone_detection.py <domain>")
        return
    
    domain = sys.argv[1]
    result = await scan_for_domain_clones(domain)
    
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    asyncio.run(main())