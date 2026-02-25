"""
Custom exception types for Phase 2 User Input Handling.
"""


class UserInputError(Exception):
    """Base exception for user input handling errors."""


class UserInputValidationError(UserInputError):
    """Raised when user preferences are invalid or inconsistent."""

