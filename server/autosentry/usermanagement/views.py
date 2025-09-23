import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login, logout
from django.contrib.sessions.models import Session

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status


from .serializers import UserSerializer
from vulnerability_scan.zap import zap_scan
from email_comms.mail_sender import EmailSender

import asyncio
from datetime import datetime
import logging

from domain_clone_detection.main_detection import scan_for_domain_clones
from logosimilarity.pipeline import compare_logos  # Your logo similarity pipeline
from logosimilarity.pipeline import generate_logo_similarity_csv  # CSV report generator


logger = logging.getLogger(__name__)

# -------------------------------
# USER MANAGEMENT VIEWS
# -------------------------------

@csrf_exempt
def register(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        serializer = UserSerializer(data)
        if serializer.is_valid():
            username = serializer.validated_data['username']
            user_email = serializer.validated_data['email']
            serializer.save()
            email_sender = EmailSender(username)
            registration_response = email_sender.send_registration_email(username, user_email)
            return JsonResponse({'message': 'User registered'}, status=201)
        return JsonResponse({'message': 'user already exists'})
    return JsonResponse({'error': 'Bad request'}, status=400)


# @csrf_exempt
# def login_view(request):
#     if request.method == 'POST':
#         data = json.loads(request.body)
#         username = data.get('username')
#         password = data.get('password')
#         user = authenticate(request, username=username, password=password)
#         if user is not None:
#             login(request, user)
#             request.session['username'] = username
#             request.session.save()
#             return JsonResponse({'message': 'Login successful'})
#         else:
#             return JsonResponse({'error': 'Invalid credentials'}, status=401)
#     else:
#         return JsonResponse({'error': 'Bad request'}, status=400)

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """
    Authenticates a user and returns JWT tokens.
    """
    username = request.data.get('username')
    password = request.data.get('password')
   
    user = authenticate(request, username=username, password=password)
    if user is None:
        return Response({"detail": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
   
    # Generate refresh and access tokens
    refresh = RefreshToken.for_user(user)
    return Response({
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }, status=status.HTTP_200_OK)

@csrf_exempt
def logout_view(request):
    if request.method == 'POST':
        request.session.flush()
        logout(request)
        return JsonResponse({"success": "Logout successful"}, status=200)
    return JsonResponse({'error': 'Bad request'}, status=400)


@csrf_exempt
def scan_with_zap(request):
    if auth_check(request):
        if request.method == 'POST':
            data = json.loads(request.body)
            url = data.get('url')
            response = zap_scan(request, url)
            return JsonResponse({'result': response}, status=200)
        return JsonResponse({'error': 'Bad request'}, status=400)
    return JsonResponse({'error': 'User is NOT authenticated'}, status=403)


def auth_check(request):
    if request.user.is_authenticated:
        return True
    return False

# -------------------------------
# DOMAIN CLONE DETECTION VIEWS
# -------------------------------

@csrf_exempt
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def scan_domain_clones(request):
    try:
        data = request.data if hasattr(request, 'data') else json.loads(request.body)
        domain = data.get('domain')
        max_results = data.get('max_results', 10)

        if not domain:
            return Response({"status": "error", "message": "Domain field is required"}, status=400)
            
        if not isinstance(max_results, int) or max_results < 1 or max_results > 50:
            return Response({"status": "error", "message": "max_results must be 1–50"}, status=400)

        logger.info(f"Starting domain clone detection scan for: {domain}")

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        try:
            result = loop.run_until_complete(scan_for_domain_clones(domain, max_results))
        finally:
            loop.close()

        logger.info(f"Domain clone detection completed for {domain}. Found {result['total_clones_found']} similar domains")

        main_url = f"https://{domain}"
        clone_urls = [f"https://{clone['domain']}" for clone in result['clone_domains']]

        logo_sim_results = compare_logos(main_url, clone_urls)  # dict: url -> dict(similarity, logo_url,...)

        for clone in result['clone_domains']:
            url = f"https://{clone['domain']}"
            logo_data = logo_sim_results.get(url, {'similarity': 0.0, 'logo_url': ''})
            clone['logo_similarity'] = logo_data.get('similarity', 0.0)
            clone['logo_url'] = logo_data.get('logo_url', '')
            clone['remarks'] = "High similarity" if clone['logo_similarity'] > 0.8 else ""


        report_data = {
            'main_url': main_url,
            'results': result['clone_domains'],
        }
        csv_dir = os.path.join('media', 'reports')
        csv_path = generate_logo_similarity_csv(report_data, output_dir=csv_dir)

        email_sender = EmailSender(request.user.email)
        email_status = email_sender.send_csv_scan_report(
            username=request.user.username,
            user_email=request.user.email,
            scan_url=main_url,
            csv_file=csv_path,
            pdf_file=""
        )
        logger.info(f"Scan report emailed: {email_status}")

        return Response({"status": "success", "data": result})

    except Exception as e:
        logger.error(f"Error in domain clone detection scan: {str(e)}")
        return Response({"status": "error", "message": f"Internal server error: {str(e)}"}, status=500)


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    return Response({
        "status": "healthy",
        "service": "domain-clone-detection",
        "timestamp": datetime.now().isoformat()
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def service_info(request):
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
            "scan": {"method": "POST", "path": "/api/domain-clone-detection/scan/", "description": "Scan for domain clones (REQUIRES AUTHENTICATION)"},
            "health": {"method": "GET", "path": "/api/domain-clone-detection/health/", "description": "Health check (PUBLIC ACCESS)"},
            "info": {"method": "GET", "path": "/api/domain-clone-detection/info/", "description": "Service information (PUBLIC ACCESS)"}
        }
    })
