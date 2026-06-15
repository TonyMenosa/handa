from django.urls import path
from . import views

app_name = 'ai_engine'

urlpatterns = [
    path('', views.ai_dashboard, name='dashboard'),
    path('predictions/<int:pk>/', views.prediction_detail, name='prediction_detail'),

    # REST-style API endpoint
    path('api/predict/', views.api_predict, name='api_predict'),
]
