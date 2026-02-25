"""
Custom exception types for the Phase 1 Data Foundation layer.
"""


class DataFoundationError(Exception):
    """Base exception for Phase 1 data foundation errors."""


class DataLoadError(DataFoundationError):
    """Raised when loading the dataset fails."""


class SchemaValidationError(DataFoundationError):
    """Raised when the dataset schema does not meet expectations."""

