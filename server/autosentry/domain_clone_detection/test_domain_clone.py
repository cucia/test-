### 4. server/domain_clone_detection/test_domain_clone.py

#!/usr/bin/env python3
"""
Test script for Domain Clone Detection Module
"""

import asyncio
import sys
import os

# Add the parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from domain_clone_detection import scan_for_domain_clones

async def test_domain_clone_detection():
    """Test the domain clone detection functionality"""
    test_domain = sys.argv[1] if len(sys.argv) > 1 else "google.com"
    print(f"Testing domain clone detection for: {test_domain}")
    print("-" * 50)
    
    try:
        result = await scan_for_domain_clones(test_domain, max_results=5)
        
        print(f"Target Domain: {result['target_domain']}")
        print(f"Scan Timestamp: {result['scan_timestamp']}")
        print(f"Total Clones Found: {result['total_clones_found']}")
        print()
        
        if result['clone_domains']:
            print("Clone Domains Found:")
            for i, clone in enumerate(result['clone_domains'], 1):
                print(f"  {i}. {clone['domain']}")
                print(f"     Similarity: {clone['similarity_score']}")
                print(f"     Registrar: {clone['registrar']}")
                print()
        else:
            print("No clone domains found.")
            
    except Exception as e:
        print(f"Error during testing: {e}")

if __name__ == "__main__":
    asyncio.run(test_domain_clone_detection())