"""
Custom File Storage: NoRenameStorage

This module defines a custom Django storage backend that prevents
overwriting of existing files in the file system.

Purpose:
- Ensures that uploaded files maintain their original names.
- Raises a ValueError if a file with the same name already exists.
- Useful for datasets or survey files where file renaming is undesirable.

Usage:
- Assign `storage=NoRenameStorage()` to a FileField in your model
  to enforce unique filenames at the time of upload.
"""

from django.core.files.storage import FileSystemStorage


class NoRenameStorage(FileSystemStorage):
    """
    Custom FileSystemStorage that disables automatic file renaming.

    Overrides the default `get_available_name` method:
    - Instead of appending a suffix to duplicate files,
      it raises an exception if the file already exists.
    """

    def get_available_name(self, name, max_length=None):
        """
        Return a valid filename or raise an error if it already exists.

        Parameters:
        - name (str): The desired file name.
        - max_length (int, optional): Maximum allowed length of the file name.

        Returns:
        - str: The same file name if it does not exist.

        Raises:
        - ValueError: If a file with the given name already exists.
        """
        if self.exists(name):
            raise ValueError(f"A file with the name '{name}' already exists.")
        return name
