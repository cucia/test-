## 2. server/clone_detection/clone_detection.py

"""
Clone Detection Module for Auto Sentry
Crawls the internet to detect potential domain clones and outputs JSON with up to 10 links.
"""

import asyncio
import aiohttp
import json
import re
import urllib.parse
from typing import List, Dict, Optional
from datetime import datetime
import hashlib
import difflib
from bs4 import BeautifulSoup
import dns.resolver
import whois
from urllib.robotparser import RobotFileParser
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CloneDetector:
    """Main class for detecting domain clones"""
    
    def __init__(self, target_domain: str, max_results: int = 10):
        self.target_domain = target_domain.lower().strip()
        self.max_results = max_results
        self.session = None
        self.clone_candidates = []
        
    async def __aenter__(self):
        """Async context manager entry"""
        connector = aiohttp.TCPConnector(limit=50, limit_per_host=10)
        timeout = aiohttp.ClientTimeout(total=30)
        self.session = aiohttp.ClientSession(
            connector=connector, 
            timeout=timeout,
            headers={'User-Agent': 'AutoSentry-CloneDetector/1.0'}
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    def generate_domain_variations(self) -> List[str]:
        """Generate potential clone domain variations"""
        variations = []
        domain_parts = self.target_domain.split('.')
        
        if len(domain_parts) >= 2:
            base_name = domain_parts[0]
            tld = '.'.join(domain_parts[1:])
            
            # Common typosquatting techniques
            variations.extend([
                f"{base_name}s.{tld}",  # Pluralization
                f"{base_name}1.{tld}",  # Number addition
                f"www-{base_name}.{tld}",  # Subdomain impersonation
                f"{base_name}-{tld.split('.')[0]}.{tld}",  # TLD insertion
                f"{base_name}.{tld.replace('.com', '.net')}",  # TLD substitution
                f"{base_name}.{tld.replace('.com', '.org')}",
                f"{base_name}.{tld.replace('.net', '.com')}",
                f"secure-{base_name}.{tld}",  # Security prefix
                f"official-{base_name}.{tld}",  # Official prefix
            ])
            
            # Character substitution
            char_subs = {'o': '0', 'i': '1', 'a': '@', 'e': '3'}
            for char, sub in char_subs.items():
                if char in base_name:
                    variations.append(f"{base_name.replace(char, sub)}.{tld}")
        
        return list(set(variations))
    
    async def check_domain_existence(self, domain: str) -> bool:
        """Check if a domain exists and is accessible"""
        try:
            # DNS resolution check
            dns.resolver.resolve(domain, 'A')
            
            # HTTP accessibility check
            async with self.session.get(f"http://{domain}", allow_redirects=True) as response:
                return response.status < 400
        except:
            return False
    
    async def get_page_content(self, url: str) -> Optional[str]:
        """Fetch page content safely"""
        try:
            async with self.session.get(url, allow_redirects=True) as response:
                if response.status == 200:
                    content = await response.text()
                    return content
        except Exception as e:
            logger.warning(f"Failed to fetch {url}: {e}")
        return None
    
    def calculate_content_similarity(self, content1: str, content2: str) -> float:
        """Calculate similarity between two page contents"""
        if not content1 or not content2:
            return 0.0
        
        # Extract text content using BeautifulSoup
        soup1 = BeautifulSoup(content1, 'html.parser')
        soup2 = BeautifulSoup(content2, 'html.parser')
        
        text1 = soup1.get_text().lower().strip()
        text2 = soup2.get_text().lower().strip()
        
        # Use difflib to calculate similarity
        return difflib.SequenceMatcher(None, text1, text2).ratio()
    
    def extract_visual_features(self, content: str) -> Dict:
        """Extract visual and structural features from HTML content"""
        soup = BeautifulSoup(content, 'html.parser')
        
        features = {
            'title': soup.title.string if soup.title else '',
            'meta_description': '',
            'logo_images': [],
            'css_classes': [],
            'form_count': len(soup.find_all('form')),
            'link_count': len(soup.find_all('a')),
            'image_count': len(soup.find_all('img'))
        }
        
        # Extract meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            features['meta_description'] = meta_desc.get('content', '')
        
        # Extract potential logo images
        img_tags = soup.find_all('img')
        for img in img_tags:
            src = img.get('src', '')
            alt = img.get('alt', '').lower()
            if 'logo' in alt or 'logo' in src.lower():
                features['logo_images'].append(src)
        
        # Extract CSS classes (potential branding indicators)
        for element in soup.find_all(class_=True):
            features['css_classes'].extend(element.get('class'))
        
        return features
    
    async def search_engines_query(self, query: str) -> List[str]:
        """Search for similar domains using search engines (mock implementation)"""
        # In a real implementation, you would use search engine APIs
        # For now, return the generated variations
        variations = self.generate_domain_variations()
        existing_domains = []
        
        for domain in variations[:20]:  # Limit to 20 for performance
            if await self.check_domain_existence(domain):
                existing_domains.append(f"http://{domain}")
        
        return existing_domains
    
    async def analyze_clone_candidate(self, candidate_url: str, target_content: str) -> Dict:
        """Analyze a potential clone candidate"""
        content = await self.get_page_content(candidate_url)
        if not content:
            return None
        
        # Calculate various similarity metrics
        content_similarity = self.calculate_content_similarity(target_content, content)
        target_features = self.extract_visual_features(target_content)
        candidate_features = self.extract_visual_features(content)
        
        # Calculate feature similarity
        title_similarity = difflib.SequenceMatcher(
            None, 
            target_features['title'].lower(), 
            candidate_features['title'].lower()
        ).ratio()
        
        # Calculate overall clone score
        clone_score = (content_similarity * 0.4 + 
                      title_similarity * 0.3 + 
                      (1.0 if any(logo in candidate_features['logo_images'] for logo in target_features['logo_images']) else 0.0) * 0.3)
        
        return {
            'url': candidate_url,
            'clone_score': clone_score,
            'content_similarity': content_similarity,
            'title_similarity': title_similarity,
            'features': candidate_features,
            'timestamp': datetime.now().isoformat()
        }
    
    async def detect_clones(self) -> List[Dict]:
        """Main method to detect clones"""
        logger.info(f"Starting clone detection for domain: {self.target_domain}")
        
        # Get content of the target domain
        target_url = f"http://{self.target_domain}"
        target_content = await self.get_page_content(target_url)
        
        if not target_content:
            logger.error(f"Could not fetch content from target domain: {self.target_domain}")
            return []
        
        # Search for potential clone candidates
        search_query = f"site:{self.target_domain.split('.')[0]}"
        candidates = await self.search_engines_query(search_query)
        
        # Add variations to candidates
        variations = self.generate_domain_variations()
        for variation in variations:
            if await self.check_domain_existence(variation):
                candidates.append(f"http://{variation}")
        
        logger.info(f"Found {len(candidates)} potential clone candidates")
        
        # Analyze each candidate
        clone_results = []
        tasks = []
        
        for candidate in candidates[:self.max_results * 2]:  # Analyze more than needed for better selection
            task = self.analyze_clone_candidate(candidate, target_content)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in results:
            if isinstance(result, dict) and result is not None:
                clone_results.append(result)
        
        # Sort by clone score and return top results
        clone_results.sort(key=lambda x: x['clone_score'], reverse=True)
        
        return clone_results[:self.max_results]
    
    def generate_report(self, clone_results: List[Dict]) -> Dict:
        """Generate the final JSON report"""
        report = {
            'target_domain': self.target_domain,
            'scan_timestamp': datetime.now().isoformat(),
            'total_clones_found': len(clone_results),
            'clones': []
        }
        
        for result in clone_results:
            report['clones'].append({
                'url': result['url'],
                'clone_score': round(result['clone_score'], 3),
                'content_similarity': round(result['content_similarity'], 3),
                'title_similarity': round(result['title_similarity'], 3),
                'detection_timestamp': result['timestamp']
            })
        
        return report

# API endpoint functions
async def scan_domain_for_clones(domain: str, max_results: int = 10) -> Dict:
    """Main API function to scan a domain for clones"""
    async with CloneDetector(domain, max_results) as detector:
        clone_results = await detector.detect_clones()
        return detector.generate_report(clone_results)

# CLI function for testing
async def main():
    """Main function for CLI testing"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python clone_detection.py <domain>")
        return
    
    domain = sys.argv[1]
    result = await scan_domain_for_clones(domain)
    
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    asyncio.run(main())