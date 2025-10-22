"""
ASGI config for Gender_Data_Lab project.

⚠️ NOTE:
This file is primarily for asynchronous server deployment (ASGI). 
It is NOT used for normal development with runserver or WSGI-based servers.
Use this only when deploying to a production server that supports ASGI.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information, see:
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""
# import os module to interact with the operating system and set environment variables
import os
from django.core.asgi import get_asgi_application

# Set the default Django settings module for the ASGI application
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Gender_Data_Lab.settings')

# Get the ASGI application for the project
application = get_asgi_application()
