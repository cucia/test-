from django.contrib.auth.models import User

def check_user_exists(username: str, email: str) -> dict:
    result = {
        "username_exists": User.objects.filter(username=username).exists(),
        "email_exists": User.objects.filter(email=email).exists(),
    }
    return result