import json
from http.client import responses

from Demos.win32ts_logoff_disconnected import username
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from sqlalchemy.sql.operators import from_

from .serializers import UserSerializer
import smtplib
from dotenv import load_dotenv
import os
from email.message import EmailMessage
from django.contrib.auth import authenticate, login, logout
from django.contrib.sessions.models import Session


from vulnerability_scan.zap import zap_scan
from email_comms.mail_sender import EmailSender
@csrf_exempt
def register(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        serializer = UserSerializer(data)
        print(serializer)
        if serializer.is_valid():
            username = serializer.validated_data['username']
            user_email = serializer.validated_data['email']
            serializer.save()
            print(f"\n\nserializer {serializer.data}\n\n")
            print(f"\n\nserializer {serializer.validated_data}\n\n")
            email_sender = EmailSender(username)
            registration_response = email_sender.send_registration_email(username, user_email)
            print(f'Username\t{username}\nuser_email\t{user_email}\nregistration response\t{registration_response}')
            return JsonResponse({'message': 'User registered'}, status=201)
        return JsonResponse({'message': 'user already exists'})
    return JsonResponse({'error': 'Bad request'}, status=400)

@csrf_exempt
def login_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        print(f"\n{username}\t{password}\n")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # set user-specific data in the session
            request.session['username'] = username
            request.session.save()
            return JsonResponse({'message': 'Login successful'})
        else:
            return JsonResponse({'error': 'Invalid credentials'}, status=401)
    else:
        return JsonResponse({'error': 'Bad request'}, status=400)

@csrf_exempt
def logout_view(request):
    # Clear session data
    if request.method=='POST':
        request.session.flush()
        logout(request)
        return JsonResponse({"success": "Logout successful"},status=200)
    return JsonResponse({'error':'Bad request'},status=400)

@csrf_exempt
def scan_with_zap(request):
    if auth_check(request):
        if request.method=='POST':
            data = json.loads(request.body)
            url=data.get('url')
            print(f"-----\n------{url}------------\n--------")
            response = zap_scan(request,url)
            return JsonResponse({'result':response},status=200)
        return JsonResponse({'error':'Bad request'},status=400)
    return JsonResponse({'error': 'User is NOT authenticated'}, status=403)


def auth_check(request):
    if request.user.is_authenticated:
        user = request.user
        print(f'User is authenticated')
        print(f'{user.username}')
        return True
    else:
        print(f'User is NOT authenticated')
        return False