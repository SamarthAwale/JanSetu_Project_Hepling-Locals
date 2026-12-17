from django.urls import path
from complaints import views

urlpatterns = [
    path('submit/', views.submit_complaint, name='complaint_submit'),
    path('chat/', views.chatbot, name='complaint_chat'),
    path('my/', views.my_complaints, name='complaint_my'),
    path('track/', views.track_complaint, name='complaint_track'),
    path('pending/', views.pending_complaints, name='complaint_pending'),
    path('<str:complaint_id>/validate/', views.validate_complaint, name='complaint_validate'),
    path('verified/', views.verified_complaints, name='complaint_verified'),
    path('<str:complaint_id>/resolve/', views.resolve_complaint, name='complaint_resolve'),
]
