"""
Custom exception types for Phase 3 Data Processing.
"""


class DataProcessingError(Exception):
    """Base exception for Phase 3 data processing errors."""


class SchemaMismatchError(DataProcessingError):
    """Raised when the processed dataset is missing required columns."""

