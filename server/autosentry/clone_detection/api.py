## 3. server/clone_detection/api.py

"""
Clone Detection API Endpoints
Provides REST API endpoints for the clone detection functionality
"""

from flask import Flask, request, jsonify, Blueprint
from flask_cors import CORS
import asyncio
import json
from datetime import datetime
import logging
from typing import Dict, Optional

# Import our clone detection module
from .clone_detection import scan_domain_for_clones

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create Blueprint for clone detection endpoints
clone_detection_bp = Blueprint('clone_detection', __name__, url_prefix='/api/clone-detection')

@clone_detection_bp.route('/scan', methods=['POST'])
def scan_domain():
    """
    POST /api/clone-detection/scan
    Scan a domain for potential clones
    
    Request Body:
    {
        "domain": "example.com",
        "max_results": 10  // optional, defaults to 10
    }
    
    Response:
    {
        "status": "success",
        "data": {
            "target_domain": "example.com",
            "scan_timestamp": "2025-09-01T12:00:00",
            "total_clones_found": 5,
            "clones": [
                {
                    "url": "http://example-clone.com",
                    "clone_score": 0.85,
                    "content_similarity": 0.78,
                    "title_similarity": 0.92,
                    "detection_timestamp": "2025-09-01T12:01:00"
                }
            ]
        }
    }
    """
    try:
        # Validate request
        if not request.is_json:
            return jsonify({
                "status": "error",
                "message": "Request must be JSON"
            }), 400
        
        data = request.get_json()
        
        # Validate required fields
        if 'domain' not in data:
            return jsonify({
                "status": "error",
                "message": "Domain field is required"
            }), 400
        
        domain = data['domain'].strip()
        max_results = data.get('max_results', 10)
        
        # Validate domain format
        if not domain or '.' not in domain:
            return jsonify({
                "status": "error",
                "message": "Invalid domain format"
            }), 400
        
        # Validate max_results
        if not isinstance(max_results, int) or max_results < 1 or max_results > 50:
            return jsonify({
                "status": "error",
                "message": "max_results must be an integer between 1 and 50"
            }), 400
        
        logger.info(f"Starting clone detection scan for domain: {domain}")
        
        # Run the async scan function
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            result = loop.run_until_complete(
                scan_domain_for_clones(domain, max_results)
            )
        finally:
            loop.close()
        
        logger.info(f"Clone detection completed for {domain}. Found {result['total_clones_found']} clones")
        
        return jsonify({
            "status": "success",
            "data": result
        }), 200
        
    except Exception as e:
        logger.error(f"Error in clone detection scan: {str(e)}")
        return jsonify({
            "status": "error",
            "message": f"Internal server error: {str(e)}"
        }), 500

@clone_detection_bp.route('/health', methods=['GET'])
def health_check():
    """
    GET /api/clone-detection/health
    Health check endpoint for the clone detection service
    """
    return jsonify({
        "status": "healthy",
        "service": "clone-detection",
        "timestamp": datetime.now().isoformat()
    }), 200

@clone_detection_bp.route('/info', methods=['GET'])
def service_info():
    """
    GET /api/clone-detection/info
    Get information about the clone detection service
    """
    return jsonify({
        "service": "Auto Sentry Clone Detection",
        "version": "1.0.0",
        "description": "Crawls the internet to detect potential domain clones",
        "endpoints": {
            "scan": {
                "method": "POST",
                "path": "/api/clone-detection/scan",
                "description": "Scan a domain for clones"
            },
            "health": {
                "method": "GET", 
                "path": "/api/clone-detection/health",
                "description": "Health check"
            },
            "info": {
                "method": "GET",
                "path": "/api/clone-detection/info", 
                "description": "Service information"
            }
        }
    }), 200

# Function to register the blueprint with the main Flask app
def register_clone_detection_routes(app: Flask):
    """Register clone detection routes with the Flask app"""
    app.register_blueprint(clone_detection_bp)
    logger.info("Clone detection routes registered successfully")

# For testing purposes
if __name__ == '__main__':
    app = Flask(__name__)
    CORS(app)
    register_clone_detection_routes(app)
    app.run(debug=True, port=5000)