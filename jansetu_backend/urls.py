from django.contrib import admin
from django.urls import path, include
from django.shortcuts import render

def index_view(request):
    return render(request, 'index.html')

def login_view(request):
    return render(request, 'login.html')

def register_view(request):
    return render(request, 'register.html')

def citizen_dashboard_view(request):
    return render(request, 'citizen_dashboard.html')

def validator_dashboard_view(request):
    return render(request, 'validator_dashboard.html')

def official_dashboard_view(request):
    return render(request, 'official_dashboard.html')

def track_view(request):
    return render(request, 'track.html')

urlpatterns = [
    path('admin/', admin.site.urls),
    # REST API Endpoints
    path('api/auth/', include('authentication.urls')),
    path('api/complaints/', include('complaints.urls')),
    path('api/analytics/', include('analytics.urls')),

    # Frontend Page Routes
    path('', index_view, name='home'),
    path('login/', login_view, name='page_login'),
    path('register/', register_view, name='page_register'),
    path('citizen-dashboard/', citizen_dashboard_view, name='page_citizen'),
    path('validator-dashboard/', validator_dashboard_view, name='page_validator'),
    path('official-dashboard/', official_dashboard_view, name='page_official'),
    path('track/', track_view, name='page_track'),
]
