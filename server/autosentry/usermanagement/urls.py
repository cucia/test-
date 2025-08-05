from tkinter.font import names

from django.urls import path
from .views import register, login_view, logout_view
from .tests import protected_view

urlpatterns = [
    # path('', views.home, name='home'),
    path('register/',register, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('check-auth/',protected_view, name='check-auth')
]