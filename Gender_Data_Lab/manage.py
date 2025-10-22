#!/usr/bin/env python
"""
manage.py

Django's command-line utility for administrative tasks.

⚠️ IMPORTANT:
Do NOT modify this file under normal circumstances. Changes can break
Django management commands and project execution. Modify ONLY in exceptional cases:
  1. Changing the default settings module for your project.
  2. Customizing command-line execution behavior (rare, advanced use).
  3. Adjusting sys.path or environment variables for complex deployment setups.

Typical usage:
    python manage.py runserver
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py <other Django commands>

"""

import os
import sys


def main():
    """
    Run administrative tasks for Django.
    This function sets the default settings module and executes
    commands passed via the command line.
    """
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Gender_Data_Lab.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
