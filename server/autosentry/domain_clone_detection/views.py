from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
import json
import asyncio
from .main_detection import scan_for_domain_clones
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

@csrf_exempt
@api_view(['POST'])
@permission_classes([IsAuthenticated])  # This endpoint requires authentication
def scan_domain_clones(request):
    """Django REST API view for domain clone scanning - REQUIRES AUTHENTICATION"""
    try:
        data = request.data if hasattr(request, 'data') else json.loads(request.body)
        domain = data.get('domain')
        max_results = data.get('max_results', 10)
        
        if not domain:
            return Response({
                "status": "error",
                "message": "Domain field is required"
            }, status=400)
        
        if not isinstance(max_results, int) or max_results < 1 or max_results > 50:
            return Response({
                "status": "error",
                "message": "max_results must be an integer between 1 and 50"
            }, status=400)
        
        logger.info(f"Starting domain clone detection scan for: {domain}")
        
        # Run async scan
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            result = loop.run_until_complete(
                scan_for_domain_clones(domain, max_results)
            )
        finally:
            loop.close()
        
        logger.info(f"Domain clone detection completed for {domain}. Found {result['total_clones_found']} similar domains")
        
        return Response({
            "status": "success",
            "data": result
        })
        
    except Exception as e:
        logger.error(f"Error in domain clone detection scan: {str(e)}")
        return Response({
            "status": "error",
            "message": f"Internal server error: {str(e)}"
        }, status=500)

@api_view(['GET'])
@permission_classes([AllowAny])  # Public access - no authentication required
def health_check(request):
    """Health check endpoint - PUBLIC ACCESS"""
    return Response({
        "status": "healthy",
        "service": "domain-clone-detection",
        "timestamp": datetime.now().isoformat()
    })

@api_view(['GET'])
@permission_classes([AllowAny])  # Public access - no authentication required
def service_info(request):
    """Service information endpoint - PUBLIC ACCESS"""
    return Response({
        "service": "Auto Sentry Domain Clone Detection",
        "version": "1.0.0",
        "description": "Detects similar domain names that could be used for phishing or impersonation",
        "detection_methods": [
            "Typosquatting (character substitution, insertion, deletion)",
            "Homograph attacks (similar-looking characters)",
            "Domain name variations (prefixes, suffixes, TLD changes)"
        ],
        "endpoints": {
            "scan": {
                "method": "POST",
                "path": "/api/domain-clone-detection/scan/",
                "description": "Scan for domain clones (REQUIRES AUTHENTICATION)"
            },
            "health": {
                "method": "GET",
                "path": "/api/domain-clone-detection/health/",
                "description": "Health check (PUBLIC ACCESS)"
            },
            "info": {
                "method": "GET",
                "path": "/api/domain-clone-detection/info/",
                "description": "Service information (PUBLIC ACCESS)"
            }
        }
    })
