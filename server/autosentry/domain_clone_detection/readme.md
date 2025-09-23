# Domain Clone Detection Module

## Overview
This module specifically detects **similar domain names** that could be used for phishing, typosquatting, or impersonation attacks. It focuses on domain-level variations rather than website content analysis.

## Features
- **Typosquatting Detection**: Character substitution, insertion, deletion, and swapping
- **Homograph Attacks**: Unicode characters that look similar to Latin characters
- **TLD Variations**: Common top-level domain substitutions
- **DNS Verification**: Checks if generated variations actually exist
- **WHOIS Lookup**: Gets registrar and registration information
- **Similarity Scoring**: Ranks results by similarity to target domain

## File Structure
```
server/
  domain_clone_detection/
    __init__.py
    domain_clone_detection.py
    api.py
    config.py
    utils.py
    test_domain_clone.py
  requirements.txt (add dependencies to existing file)
```

## Installation Steps

1. **Create the module directory:**
   ```bash
   mkdir server/domain_clone_detection
   ```

2. **Copy all files into the directory structure as shown above**

3. **Add dependencies to server/requirements.txt:**
   ```
   flask>=2.3.0
   flask-cors>=4.0.0
   aiohttp>=3.8.0
   dnspython>=2.3.0
   python-whois>=0.8.0
   requests>=2.31.0
   python-dotenv>=1.0.0
   unicodedata2>=15.1.0
   cryptography>=41.0.0
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Integrate with main app:**
   In your main Flask app file:
   ```python
   from domain_clone_detection import register_domain_clone_routes
   
   # Register the routes
   register_domain_clone_routes(app)
   ```

## API Endpoints

### Scan for Domain Clones
```bash
POST /api/domain-clone-detection/scan
Content-Type: application/json

{
  "domain": "example.com",
  "max_results": 10
}
```

### Response Format
```json
{
  "status": "success",
  "data": {
    "target_domain": "example.com",
    "scan_timestamp": "2025-09-02T00:45:00",
    "total_clones_found": 3,
    "clone_domains": [
      {
        "domain": "examp1e.com",
        "similarity_score": 0.923,
        "detection_timestamp": "2025-09-02T00:45:15",
        "registrar": "GoDaddy"
      }
    ]
  }
}
```

### Other Endpoints
- `GET /api/domain-clone-detection/health` - Health check
- `GET /api/domain-clone-detection/info` - Service information  
- `GET /api/domain-clone-detection/variations/<domain>` - Preview variations (testing)

## Testing
Run the test script:
```bash
python domain_clone_detection/test_domain_clone.py google.com
```

## Configuration
Environment variables (optional):
```
DOMAIN_CLONE_DNS_TIMEOUT=3
DOMAIN_CLONE_MAX_CONCURRENT=50
DOMAIN_CLONE_MAX_RESULTS=10
DOMAIN_CLONE_ENABLE_WHOIS=true
```

The complete module files are provided in the following sections.


##sample commands:
# Login and get JWT tokens properly
$loginBody = @{
    username = "admin"
    password = "admin123"
} | ConvertTo-Json

$response = Invoke-RestMethod -Uri "http://localhost:8000/api/auth/login/" -Method POST -Body $loginBody -ContentType "application/json"

# Check the response structure
$response

# Extract the access token (not "token")
$accessToken = $response.access

# Check the token
$accessToken

# Use correct Bearer format for JWT
$headers = @{ Authorization = "Bearer $accessToken" }
$scanBody = @{ domain = "google.com"; max_results = 3 } | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/domain-clone-detection/scan/" -Method POST -Body $scanBody -ContentType "application/json" -Headers $headers

Let's See the Detailed Results:
powershell
# Get the full clone domain details
$result = Invoke-RestMethod -Uri "http://localhost:8000/api/domain-clone-detection/scan/" -Method POST -Body $scanBody -ContentType "application/json" -Headers $headers

# View the complete data
$result.data
$result.data.clone_domains

#sample 
{
  "status": "success",
  "data": {
    "target_domain": "google.com",
    "scan_timestamp": "2025-09-07T22:54:57.788687",
    "total_clones_found": 3,
    "clone_domains": [...]
  }
}

