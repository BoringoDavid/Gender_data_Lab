"""
Django Models for Gender_Data_Lab Application

This module defines the core database schema used by the Gender_Data_Lab project.
It includes models for handling data uploads, survey management, indicators,
contact messages, and chatbot user feedback.

Each model follows Django’s ORM structure, with custom validation and file management
integrated to ensure data consistency and system integrity.

Major Components:
- DataFileUpload: Handles upload and validation of analytical data files. was the one from recording and injecting data into warehouse either fromm internal or external sources. 
  but now it is not in use since no longer fetching data from external sources. either warehouse or internal sources. now the current use are the remaining models.
- Survey: Represents survey datasets (EICV, LFS, IBES, etc.) with validation logic, and this is the main point for accessing survey files. used to
  genereate indicators on analyst page and also for searching indicators on the search page. not only that, it is also used to fetch indicators on the dashboard page and index page.
- IndicatorSector & Indicator: Define relationships between surveys and their analytical indicators.
- ContactMessage: Stores messages from the website contact form which is used to collect feedback from users for any section of the Platform
- Chatbot_User_Feedback: Tracks user interactions and feedback from the AI chatbot this is for feedback collection from chatbot users only means it is only available on the chatbot page.
  and also it is matching with the assessing metrics of the chatbot.
"""

# ===============================
# Import Required Dependencies
# ===============================
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
import os
from django.dispatch import receiver
from django.db.models.signals import pre_delete
from .validators import validate_year_only
from .storage import NoRenameStorage  # Custom file storage preventing file name overwrite


# ====================================================
#Model: DataFileUpload
# ----------------------------------------------------
# Handles upload and metadata tracking for both
# internal and external data files used in the project.
# ====================================================
class DataFileUpload(models.Model):
    # Supported file type formats for ingestion
    FILE_TYPES = [
        ('csv', 'CSV'),
        ('xls', 'Excel (.xls)'),
        ('xlsx', 'Excel (.xlsx)'),
        ('dta', 'Stata (.dta)'),
        ('sav', 'SPSS (.sav)'),
        ('sps', 'SPSS (.sps)'),
        ('spv', 'SPSS (.spv)'),
    ]

    # File source categories
    SOURCE_TYPES = [
        ('internal', 'Internal'),
        ('external', 'External'),
    ]

    # Frequency options for internal survey updates
    TIME_FREQUENCY_CHOICES = [
        ('After 5 years', 'After 5 years'),
        ('After 4 years', 'After 4 years'),
        ('After 3 years', 'After 3 years'),
        ('After 2 years', 'After 2 years'),
        ('annual', 'Annual'),
        ('quarterly', 'Quarterly'),
        ('monthly', 'Monthly'),
    ]

    # Core fields (table columns names  )
    file = models.FileField(upload_to='data_uploads/')
    file_type = models.CharField(max_length=10, choices=FILE_TYPES, editable=False)
    source_type = models.CharField(max_length=10, choices=SOURCE_TYPES, blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    # Internal data metadata
    survey_name = models.CharField(max_length=255, blank=True, null=True)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    time_frequency = models.CharField(max_length=20, choices=TIME_FREQUENCY_CHOICES, blank=True, null=True)
    internal_description = models.TextField(
        blank=True,
        null=True,
        help_text="Indicators defined by admin (predefined before Elasticsearch)."
    )

    # External data metadata
    external_file_name = models.CharField(max_length=255, blank=True, null=True)
    file_section_from = models.CharField(max_length=255, blank=True, null=True)
    external_description = models.TextField(blank=True, null=True)

    def clean(self):
        """
        Validate field logic and enforce file and date constraints.
        """
        today = timezone.now().date()

        # Prevent future start or end dates
        if self.start_date and self.start_date > today:
            raise ValidationError("Start date cannot be in the future.")
        if self.end_date and self.end_date > today:
            raise ValidationError("End date cannot be in the future.")

        # Validate and assign the file extension type
        if self.file:
            ext = os.path.splitext(self.file.name)[1][1:].lower()
            if ext not in dict(self.FILE_TYPES):
                raise ValidationError(f"Unsupported file type: .{ext}")
            self.file_type = ext

    def save(self, *args, **kwargs):
        """
        Override save() to trigger validation before persisting the model.
        """
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        """
        Display file name and source in the admin interface.
        """
        return f"{self.file.name} ({self.source_type})"


# ====================================================
# Model: Survey
# ----------------------------------------------------
# Represents survey datasets (EICV, LFS, IBES, etc.)
# Includes validation for duplicate uploads and date logic.
# ====================================================
class Survey(models.Model):
    survey_id = models.AutoField(primary_key=True)

    FILE_TYPES = [
        ('csv', 'CSV'),
        ('xls', 'Excel (.xls)'),
        ('xlsx', 'Excel (.xlsx)'),
        ('dta', 'Stata (.dta)'),
        ('sav', 'SPSS (.sav)'),
        ('sps', 'SPSS (.sps)'),
        ('spv', 'SPSS (.spv)'),
    ]

    SURVEY_NAME_CHOICES = [
        ('ibes', 'IBES'),
        ('eicv', 'EICV'),
        ('lfs', 'LFS'),
        ('est_census', 'EST_CENSUS')
    ]

    # File storage uses a custom class preventing renaming conflicts
    file = models.FileField(upload_to='survey_files/', storage=NoRenameStorage())
    survey_name = models.CharField(max_length=100, choices=SURVEY_NAME_CHOICES)
    survey_Phase = models.IntegerField(blank=True, null=True)
    year = models.DateField(validators=[validate_year_only])

    def __str__(self):
        return f"{self.survey_name} (Phase {self.survey_Phase}) - {self.year.year}"

    def clean(self):
        """
        Prevent file name duplication and ensure validation consistency.
        """
        super().clean()

        if not self.pk and self.file:
            file_path = self.file.name.replace('\\', '/')
            try:
                if self.file.storage.exists(file_path):
                    raise ValidationError({
                        'file': f"A file with the name '{file_path}' already exists. "
                                "Please rename the file before uploading."
                    })
            except ValueError as e:
                raise ValidationError({'file': str(e)})

    def save(self, *args, **kwargs):
        """
        Full validation before save to database.
        """
        self.full_clean()
        super().save(*args, **kwargs)


# Automatically delete associated file when a Survey is deleted
@receiver(pre_delete, sender=Survey)
def delete_file_on_delete(sender, instance, **kwargs):
    if instance.file:
        instance.file.delete(save=False)


# ====================================================
# Model: IndicatorSector
# ----------------------------------------------------
# Groups related indicators under a defined survey sector
# (e.g., Education, Labor, Health).
# ====================================================
class IndicatorSector(models.Model):
    surveys = models.ManyToManyField('Survey', blank=True)
    name = models.CharField(max_length=200, unique=True)

    def __str__(self):
        return self.name


# ====================================================
# Model: Indicator
# ----------------------------------------------------
# Represents measurable indicators linked to a specific survey and sector.
# ====================================================
class Indicator(models.Model):
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name="indicators")
    sector = models.ForeignKey(IndicatorSector, on_delete=models.CASCADE,
                               related_name="indicators", default=5, null=True)
    indicator_name = models.CharField(max_length=250, unique=True)
    is_active = models.BooleanField(default=False)

    def __str__(self):
        return self.indicator_name


# ====================================================
# Model: ContactMessage
# ----------------------------------------------------
# Stores contact form submissions from the web interface.
# ====================================================
class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.email}"


# ====================================================
#Model: Chatbot_User_Feedback
# ----------------------------------------------------
# Tracks user interaction and feelings about reply gained (like/dislike)
# from chatbot sessions, for evaluation and improvement.
# ====================================================
class Chatbot_User_Feedback(models.Model):
    session_id = models.CharField(max_length=64, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    rating_type = models.CharField(max_length=10, choices=[('like', 'Like'), ('dislike', 'Dislike')])
    feedback_choices = models.JSONField(blank=True, null=True)
    comment = models.TextField(blank=True, null=True)
    ai_message_text = models.TextField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)

    def __str__(self):
        return f"{self.rating_type} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"
