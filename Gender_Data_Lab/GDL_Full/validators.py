"""
Custom Validator: validate_year_only

Purpose:
- Ensures that a DateField represents only a year.
- Enforces that the date input is set to January 1st of the specified year.
- Useful for survey or dataset models where only the year matters.

Usage:
- Add this validator to a Django DateField in a model:
    year = models.DateField(validators=[validate_year_only])
"""

from django.core.exceptions import ValidationError


def validate_year_only(value):
    """
    Validate that a date field represents only a year.

    Parameters:
    - value (datetime.date): The date value to validate.

    Raises:
    - ValidationError: If the month is not January or the day is not 1.
    """
    if value.month != 1 or value.day != 1:
        raise ValidationError(
            "Only the year is allowed. Please enter as January 1st of the year."
        )
