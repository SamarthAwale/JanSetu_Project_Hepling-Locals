from django.urls import path
from analytics import views

urlpatterns = [
    path('', views.get_analytics, name='analytics_overview'),
]
