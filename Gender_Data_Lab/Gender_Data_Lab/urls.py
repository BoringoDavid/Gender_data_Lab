"""
URL Configuration for Gender_Data_Lab project.

This file defines the routing of HTTP requests to the appropriate Django views.
It acts as the main "URL dispatcher" for the project.

⚠️ Notes for developers:
- Do NOT change the admin path unless necessary.
- Core application URLs are mounted here; additional apps should be included at app-level `urls.py`.
- Any new app added to the project should have its URLs included via `include()` here or via the core app.
"""

# Import necessary modules from Django for project root URL configuration
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Admin site route
    path('admin/', admin.site.urls),

    # Mount the core application 'GDL_Full' URLs
    # This includes all app-level URL patterns defined in GDL_Full/urls.py
    path('', include('GDL_Full.urls')),
]
