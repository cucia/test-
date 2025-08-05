from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password


from .models import User
from django.contrib.auth.hashers import make_password, check_password

class UserSerializer:
    def __init__(self, data):
        self.data = data
        self.validated_data = {}
        self.errors = {}

    def is_valid(self):
        username = self.data.get('username')
        email = self.data.get('email')

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            self.errors['username'] = 'Username already exists'

        # Check if email already exists
        if User.objects.filter(email=email).exists():
            self.errors['email'] = 'Email already exists'

        if self.errors:
            return False

        self.validated_data = {
            'username': username,
            'email': email,
            'password': self.data.get('password')
        }
        return True



    def save(self):
        hashed_password = make_password(self.validated_data['password'])
        user = User.objects.create(
            username=self.validated_data['username'],
            email=self.validated_data['email'],
            password=hashed_password,
        )
        return user



class LoginSerializer:
    def __init__(self, data):
        self.data = data
        self.validated_data = {}
        self.errors={}

    def is_valid(self):
        if not self.data.get('username') or not self.data.get('password'):
            self.errors['general'] = 'Both username and password are required'
            return False
        return True

    def check_credentials(self):
        # username = self.validated_data['username']
        # raw_password = self.validated_data['password']
        username = self.data['username']
        raw_password = self.data['password']

        try:
            user = User.objects.get(username=username)
            if check_password(raw_password, user.password):
                return user
            self.errors['password'] = 'Incorrect password'
        except User.DoesNotExist:
            self.errors['username'] = 'Username does not exist'

        return None
