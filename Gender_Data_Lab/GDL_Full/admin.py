"""
Admin configuration for the Gender_Data_Lab project.

This file defines how models appear and behave in the Django Admin interface.  
It includes:
- Custom display formatting for models
- Server synchronization actions
- Enhanced list and filtering options
- UI customization (titles, forms, CSS)
  
Notes for developers:
- Avoid changing admin URLs unless necessary for routing.
- When adding a new model, always register it with clear display and filter options.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import *
from django import forms
from django.urls import path, reverse
from django.http import HttpResponseRedirect
from django.contrib import messages
import requests
import csv
from django.http import HttpResponse

# Admin panel titles
admin.site.site_header = "GENDER Data Lab platform"
admin.site.site_title = "GENDER Data Lab platform Admin Portal"
admin.site.index_title = "Welcome to the GENDER Data Lab platform Admin Dashboard"

# Custom action to sync selected files to server
@admin.action(description='Send to server')
def sync_selected_to_server(modeladmin, request, queryset):
    api_url = "https://yourserver.com/api/sync/"  # Replace with your real API endpoint
    for obj in queryset:
        data = {
            "id": obj.id,
            "file_type": obj.file_type,
            "source_type": obj.source_type,
            "uploaded_at": obj.uploaded_at.isoformat(),
            "start_date": obj.start_date.isoformat() if obj.start_date else None,
            "end_date": obj.end_date.isoformat() if obj.end_date else None,
        }
        try:
            response = requests.post(api_url, json=data)
            if response.status_code == 200:
                messages.success(request, f"File {obj.id} sent to server successfully.")
            else:
                messages.error(request, f"Failed to send file {obj.id}. Status: {response.status_code}")
        except requests.RequestException as e:
            messages.error(request, f"Error sending file {obj.id}: {e}")

@admin.register(DataFileUpload)
class DataFileUploadAdmin(admin.ModelAdmin):
    list_display = ('file_link', 'file_type', 'source_type', 'uploaded_at', 'start_date', 'end_date')
    list_filter = ('file_type', 'source_type', 'uploaded_at')
    search_fields = ('file', 'survey_name', 'external_file_name')
    ordering = ('-uploaded_at',)
    actions = [sync_selected_to_server]

    def file_link(self, obj):
        if obj.file:
            return format_html('<a href="{}" target="_blank">{}</a>', obj.file.url, obj.file.name)
        return "-"
    file_link.short_description = 'File'

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        extra_context['title'] = "Uploaded Data Files Overview"
        extra_context['sync_all_url'] = reverse('admin:sync_all_files')
        return super().changelist_view(request, extra_context=extra_context)

    def change_view(self, request, object_id, form_url='', extra_context=None):
        extra_context = extra_context or {}
        extra_context['title'] = "Edit Uploaded File Details"
        return super().change_view(request, object_id, form_url, extra_context=extra_context)

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path("sync-all/", self.admin_site.admin_view(self.sync_all_files), name="sync_all_files"),
        ]
        return custom_urls + urls

    def sync_all_files(self, request):
        api_url = "https://yourserver.com/api/sync/"  # Replace with your real API endpoint
        for obj in DataFileUpload.objects.all():
            data = {
                "id": obj.id,
                "file_type": obj.file_type,
                "source_type": obj.source_type,
                "uploaded_at": obj.uploaded_at.isoformat(),
                "start_date": obj.start_date.isoformat() if obj.start_date else None,
                "end_date": obj.end_date.isoformat() if obj.end_date else None,
            }
            try:
                response = requests.post(api_url, json=data)
                if response.status_code != 200:
                    messages.error(request, f"Failed to sync {obj.id}: {response.status_code}")
            except Exception as e:
                messages.error(request, f"Error syncing {obj.id}: {e}")

        messages.success(request, "All records synced.")
        return HttpResponseRedirect("../")

from .models import *
import csv
from django.http import HttpResponse
from django.http import HttpResponseRedirect
# from django.urls import path

# =====================================================================
# Admin Panel Metadata — Branding and Custom Titles
# =====================================================================
admin.site.site_header = "GENDER Data Lab Platform"
admin.site.site_title = "GENDER Data Lab Platform Admin Portal"
admin.site.index_title = "Welcome to the GENDER Data Lab Admin Dashboard"


# =====================================================================
# SurveyAdmin — Manage Survey Records
# =====================================================================
@admin.register(Survey)
class SurveyAdmin(admin.ModelAdmin):
    """
    Admin interface for Survey model.
    Displays all survey entries, allowing filtering by year,
    searching by name, and associating uploaded files.
    """
    list_display = ('survey_id', 'survey_name', 'year', 'file')
    search_fields = ('survey_name',)
    list_filter = ('year',)


# =====================================================================
# IndicatorAdmin — Manage Indicators and Status Visualization
# =====================================================================
@admin.register(Indicator)
class IndicatorAdmin(admin.ModelAdmin):
    """
    Admin interface for Indicator model.
    Includes a custom progress visualization showing
    the proportion of active vs inactive indicators.
    """
    change_list_template = "GDL_Full/indicator/change_list.html"

    list_display = ('indicator_name', 'survey', 'is_active')
    list_filter = ('survey', 'is_active')
    list_editable = ('is_active',)
    search_fields = ('indicator_name',)

    def changelist_view(self, request, extra_context=None):
        """Extend the changelist view to include a status bar summary."""
        response = super().changelist_view(request, extra_context)

        try:
            cl = response.context_data['cl']
            qs = cl.queryset  # Filtered queryset
        except (AttributeError, KeyError):
            return response

        total = qs.count()
        active = qs.filter(is_active=True).count()
        inactive = qs.filter(is_active=False).count()

        active_percent = round((active / total * 100), 1) if total else 0
        inactive_percent = round((inactive / total * 100), 1) if total else 0

        # Build a formatted HTML progress bar for admin dashboard
        status_bar = format_html(
            """
            <div class="indicator-status-bar">
                <h3>Indicators Progress Overview</h3>
                <div class="progress">
                    <div class="active" style="width:{}%;">Active: {}%</div>
                    <div class="inactive" style="width:{}%;">Inactive: {}%</div>
                </div>
                <p>Total: {} | Active: {} | Inactive: {}</p>
            </div>
            """,
            active_percent, active_percent,
            inactive_percent, inactive_percent,
            total, active, inactive
        )

        response.context_data['status_bar'] = status_bar
        return response


# =====================================================================
# IndicatorSectorAdmin — Table for Managing Sector Assignments to Indicators
# =====================================================================
class IndicatorSectorForm(forms.ModelForm):
    """Custom form to render survey relationships with checkboxes."""
    class Meta:
        model = IndicatorSector
        fields = '__all__'
        widgets = {
            'surveys': forms.CheckboxSelectMultiple(attrs={'class': 'custom-checkbox-list'}),
        }


@admin.register(IndicatorSector)
class IndicatorSectorAdmin(admin.ModelAdmin):
    """
    Admin interface for IndicatorSector model.
    Allows managing indicator groupings by sector and
    linking multiple surveys interactively.
    """
    form = IndicatorSectorForm
    list_display = ('id', 'name')
    search_fields = ('name',)
    ordering = ('name',)
    list_filter = ('name',)

    class Media:
        css = {
            'all': ('css/admin_custom.css',)  # Load custom CSS for admin
        }


# =====================================================================
#ContactMessageAdmin — Table for Managing Incoming User Messages or feedback
# =====================================================================
@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    """
    Admin interface for ContactMessage model.
    Enables administrators to view, filter, and search
    contact form submissions received from the platform.
    """
    list_display = ('name', 'email', 'submitted_at', 'short_message')
    list_filter = ('submitted_at',)
    search_fields = ('name', 'email', 'message')
    ordering = ('-submitted_at',)

    def short_message(self, obj):
        """Show a truncated message preview for cleaner admin view."""
        return (obj.message[:50] + '...') if len(obj.message) > 50 else obj.message
    short_message.short_description = 'Message Preview'
# Registering the csv downloadable chatbot feedback table
def export_feedback_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="chatbot_feedback.csv"'
    writer = csv.writer(response)
    writer.writerow(['session_id', 'timestamp', 'rating_type', 'feedback_choices', 'comment', 'ai_message_text', 'user_agent', 'ip_address'])
    for obj in queryset:
        writer.writerow([obj.session_id, obj.timestamp, obj.rating_type, obj.feedback_choices, obj.comment, obj.ai_message_text, obj.user_agent, obj.ip_address])
    return response

export_feedback_csv.short_description = "Export Selected Feedback as CSV"

@admin.register(Chatbot_User_Feedback)
class ChatFeedbackAdmin(admin.ModelAdmin):
    list_display = ('session_id', 'timestamp', 'rating_type', 'feedback_choices', 'comment', 'ai_message_text', 'user_agent', 'ip_address')
    list_filter = ('rating_type', 'timestamp', 'feedback_choices')
    search_fields = ('session_id', 'ai_message_text', 'feedback_choices')
    actions = [export_feedback_csv]
