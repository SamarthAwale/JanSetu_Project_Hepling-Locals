from django.urls import path
from authentication import views

urlpatterns = [
    path('register/', views.register_user, name='auth_register'),
    path('login/', views.login_user, name='auth_login'),
    path('profile/', views.get_profile, name='auth_profile'),
    path('verify-token/', views.verify_token, name='auth_verify_token'),
]
