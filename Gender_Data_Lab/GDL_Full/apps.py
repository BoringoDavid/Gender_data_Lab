"""
App configuration file for the GDL_Full application.

This file defines the configuration class for the GDL_Full app,
which is responsible for initializing app-specific settings and signals
when Django starts.

Notes for developers:
- Do NOT rename this file or the class unless you also update it in
  the `INSTALLED_APPS` section of your project's `settings.py`.
- The `name` attribute must always match the actual Python package name of the app.
"""

from django.apps import AppConfig


class GdlFullConfig(AppConfig):
    """
    Configuration class for the GDL_Full app.

    Handles initialization logic specific to this app,
    such as signal registration, app-level setup, and default field configuration.
    """
    default_auto_field = 'django.db.models.BigAutoField'  # Ensures large auto-incrementing primary keys by default
    name = 'GDL_Full'  # Django uses this to locate the app within the project
