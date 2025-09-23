from django.urls import path
from .views import register, login_view, logout_view,scan_with_zap, scan_domain_clones, health_check, service_info
# logo_similarity_view

# from .tests import protected_view

urlpatterns = [
    # path('', views.home, name='home'),
    path('register/',register, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    # path('check-auth/',protected_view, name='check-auth'),
    path('zap-scan/',scan_with_zap,name='zap-scan'),
    path('scan/', scan_domain_clones, name='scan'),
    path('health/',health_check, name='health'),
    path('info/', service_info, name='info'),
    # path('logo-similarity/', logo_similarity_view, name='logo-similarity'),
]