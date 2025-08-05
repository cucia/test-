import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .serializers import UserSerializer
import smtplib
from dotenv import load_dotenv
import os
from email.message import EmailMessage
from django.contrib.auth import authenticate, login, logout
from django.contrib.sessions.models import Session

class EmailSender:
    def __init__(self, recipient: str):
        load_dotenv()
        self.sender = os.getenv("SENDER")  # Your Gmail
        self.password = os.getenv("APP_PASSWORD")  # App password
        self.recipient = recipient

    # send registration email
    def send_registration_email(self, username, user_email: str):
        print(f"Preparing to send registration email to {user_email}")
        msg = EmailMessage()
        msg['Subject'] = "Welcome to AutoSentry"
        msg['From'] = self.sender
        msg['To'] = user_email
        msg.set_content(f"Dear {username}, welcome to AutoSentry! We are excited to have you on board.")
        print(f"Sending registration email to {username} at {user_email}")
        try:
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as s:  # Use SSL
                s.login(self.sender, self.password)
                s.send_message(msg)
            print(f"Registration email sent to {username} at {user_email}")
            return {"status": "Registration email sent successfully"}
        except Exception as e:
            print(f"Failed to send registration email: {str(e)}")
            return {"status": f"Failed to send registration email: {str(e)}"}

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