"""Shared utilities for the application.

This package contains reusable modules that eliminate code duplication
across services:

- response: Consistent API response envelope formatting
- validation: Common input validation functions
- service_helpers: Decorator for timing, logging, and error handling
"""

from app.utils.response import error_response, success_response
from app.utils.service_helpers import service_operation
from app.utils.validation import (
    paginate,
    validate_email,
    validate_pagination,
    validate_positive_id,
    validate_positive_number,
    validate_required_string,
)

__all__ = [
    "error_response",
    "paginate",
    "service_operation",
    "success_response",
    "validate_email",
    "validate_pagination",
    "validate_positive_id",
    "validate_positive_number",
    "validate_required_string",
]
