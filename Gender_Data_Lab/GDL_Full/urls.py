"""
URL Configuration for GDL_Full App

This file maps HTTP routes to corresponding Django views in the GDL_Full app.
Related URLs serving the same page or feature are grouped together under
comment headers for better readability and maintainability.

Notes:
- Keep URL patterns organized by feature/page.
- Use descriptive `name` attributes for reverse URL lookups.
"""

from django.urls import path
from django.conf import settings
from . import views
from . import admin

urlpatterns = [
    # ===========================
    # Main / Home Page
    # ===========================
    path('', views.index, name='index'),
    # path('', admin.index, name='index'),

    # ===========================
    # 🤖 AI Analytics & Chatbot Pages
    # ===========================
    path('ai_analytics/', views.ai_analytics, name='ai_analytics'),
    path("chat/", views.chat, name="chat"),
    path("chatusefeedback/", views.chatusefeedback, name="chatusefeedback"),

    # ===========================
    # Indicator Management / Analysis
    # ===========================
    
    path('indicator_search/', views.indicator_search, name='indicator_search'),
    path('indicator/<int:indicator_id>/', views.selected_indicator, name='indicator'),  
    path('Visualisation/', views.chart_view, name='Visualisation'),

    # ===========================
    # ANALYST PAGES
    # ===========================
    path('analyze_indicator/<int:survey_id>/', views.analyze_indicator, name='analyze_indicator'),
    path('get-indicators/<int:survey_id>/', views.get_indicators, name='get_indicators'),
    path('download-report/<str:filename>/', views.download_report, name='download_report'),
    path('analyst-report/', views.analyst_report, name='analyst_report'),

    # ===========================
    # Authentication Pages
    # ===========================
    path('analyst-login/', views.custom_login, name='custom_login'),
    path('logout/', views.analyst_logout, name='analyst_logout'),

    # ===========================
    # Contact Page
    # ===========================
    path('contact_us/', views.contact_us, name='contact_us'),
]
