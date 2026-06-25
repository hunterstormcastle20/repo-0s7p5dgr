"""Shared response formatting utilities.

Provides a consistent API response envelope used across all services.
"""

from datetime import datetime, timezone
from typing import Any


def success_response(data: Any, **extra: Any) -> dict[str, Any]:
    """Build a successful response envelope."""
    response: dict[str, Any] = {
        "success": True,
        "error": None,
        "data": data,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    response.update(extra)
    return response


def error_response(code: str, message: str) -> dict[str, Any]:
    """Build an error response envelope."""
    return {
        "success": False,
        "error": {"code": code, "message": message},
        "data": None,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
