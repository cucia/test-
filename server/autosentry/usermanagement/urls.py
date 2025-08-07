from django.urls import path
from .views import register, login_view, logout_view,scan_with_zap
# from .tests import protected_view

urlpatterns = [
    # path('', views.home, name='home'),
    path('register/',register, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    # path('check-auth/',protected_view, name='check-auth'),
    path('zap-scan/',scan_with_zap,name='zap-scan')
]