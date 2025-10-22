"""
WSGI config for Gender_Data_Lab project.

⚠️ NOTE:
This file is used for deploying the project on production servers
that support WSGI (e.g., Gunicorn, uWSGI, Apache mod_wsgi). 
It is NOT used for local development with `runserver`.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information, see:
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""
# import os module to interact with the operating system and set environment variables
import os
from django.core.wsgi import get_wsgi_application

# Set the default Django settings module for the WSGI application
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Gender_Data_Lab.settings')

# Get the WSGI application for the project
application = get_wsgi_application()
