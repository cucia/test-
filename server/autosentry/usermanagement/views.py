from django.shortcuts import render, HttpResponse
from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import RegisterSerializer, LoginSerializer
from email_comms.mail_sender import EmailSender

# Create your views here.
# def home(request):
#     return HttpResponse("Welcome to the User Management System")

class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        print(f"RegisterView received data: {request.data}")
        if serializer.is_valid():
            serializer.save()
            username = serializer.validated_data['username']
            user_email = serializer.validated_data['email']
            print(f"User {username}registered with email: {user_email}")
            email_sender = EmailSender(username)
            registration_response = email_sender.send_registration_email(username, user_email)
            return Response({
                "message": "User registered successfully",
                "email_status": registration_response
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = authenticate(
                username=serializer.validated_data['username'],
                password=serializer.validated_data['password']
            )
            if user:
                return Response({"message": "Login successful"})
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)