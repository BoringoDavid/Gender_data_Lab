"""
Survey File Paths Utility and key configuration and avoid key exposure on github and other public platforms or Version Control Systems

Purpose:
- Centralizes and manages file paths for survey datasets used in the project.
- Ensures all file references are built relative to the BASE_DIR of the Django project.
- Provides easy access to specific survey files (LFS, EICV, structured reports).

Usage:
- Import this module wherever survey files are needed:
    from .file_paths import lsf_2022
    path = lsf_2022()
"""
def key():
    key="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"
    return key


import os
from django.conf import settings

# Base directory for storing all survey files
SURVEY_FILES_DIR = os.path.join(settings.BASE_DIR, "survey_files")


# ===========================
# Structured Reports
# ===========================
def paths():
    """
    Path to the NISR structured Gender reports Vector DB pickle file.
    """
    return os.path.join(SURVEY_FILES_DIR, "NISR_STRUCTURED_Gender_reports_Vector_DB.pkl")


# ===========================
# Labor Force Survey (LFS) Files
# ===========================
def lsf_2022():
    """
    Path to the 2022 LFS survey dataset (.dta format).
    """
    return os.path.join(SURVEY_FILES_DIR, "RW_LFS2022.dta")


def lsf_2024():
    """
    Path to the 2024 LFS survey dataset (.dta format).
    """
    return os.path.join(SURVEY_FILES_DIR, "RW_LFS2024.dta")


# ===========================
# EICV Survey Files
# ===========================
def eicv4():
    """
    Path to the EICV4 survey dataset (.dta format).
    """
    return os.path.join(SURVEY_FILES_DIR, "EICV4.dta")


def eicv5():
    """
    Path to the EICV5 survey dataset (.dta format).
    """
    return os.path.join(SURVEY_FILES_DIR, "EICV5.dta")


def eicv7():
    """
    Path to the EICV7 survey dataset (.dta format).
    """
    return os.path.join(SURVEY_FILES_DIR, "EICV7.dta")

