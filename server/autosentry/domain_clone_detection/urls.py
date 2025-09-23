from django.urls import path
from . import views

app_name = 'domain_clone_detection'

urlpatterns = [
    path('scan/', views.scan_domain_clones, name='scan'),
    path('health/', views.health_check, name='health'),
    path('info/', views.service_info, name='info'),
]
