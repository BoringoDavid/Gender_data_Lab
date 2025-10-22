"""
Forms configuration for the GDL_Full application.

This file defines Django form classes that handle user input,
validation, and data submission for specific models within the app.

📬 Current Form:
- ContactForm: Used to collect user feedback or inquiries via the contact page.

⚠️ Notes for developers:
- Always use Django’s built-in `forms.ModelForm` for forms linked to models.
- When adding new forms, define their fields explicitly for security and clarity.
- Ensure model relationships (ForeignKey, ManyToMany) are properly handled if included.
"""

from django import forms
from .models import ContactMessage


class ContactForm(forms.ModelForm):
    """
    Form class for handling contact messages.

    This form is directly linked to the `ContactMessage` model
    and is used to collect the user's name, email, and message.
    Django automatically handles form validation and mapping
    between form fields and model attributes.
    """
    
    class Meta:
        model = ContactMessage  # Model associated with this form
        fields = ['name', 'email', 'message']  # Fields to display and process in the form
