# from django.db import models
#
# # Create your models here.
# from django.db import models
# from django.contrib.auth.models import AbstractUser


# userapi/models.py

from django.db import models


from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    # Add custom fields if needed
    pass

# class User(models.Model):
#     username = models.CharField(max_length=100)
#     email = models.EmailField()
#     password = models.CharField(max_length=100)
#
#     def __str__(self):
#         return self.username


# class CustomUser(AbstractUser):
#     email = models.EmailField(unique=True)
#
#     def __str__(self):
#         return self.username

# class User(models.Model):
#     username = models.CharField(max_length=150, unique=True)
#     email = models.EmailField(unique=True)
#     password = models.CharField(max_length=128)
#
