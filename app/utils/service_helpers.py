"""Shared service-layer helpers.

Provides a decorator for consistent timing, logging, and error handling
across all service functions.
"""

import functools
import logging
import time
from collections.abc import Callable
from typing import Any

from app.utils.response import error_response


def service_operation(logger: logging.Logger) -> Callable:
    """Decorator that wraps a service function with timing, logging, and error handling.

    The wrapped function should return a response dict (via success_response/error_response).
    On unhandled exceptions, an INTERNAL_ERROR response is returned automatically.
    """

    def decorator(func: Callable[..., dict[str, Any]]) -> Callable[..., dict[str, Any]]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> dict[str, Any]:
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                elapsed = time.time() - start_time
                if result.get("success"):
                    logger.info(f"{func.__name__} completed in {elapsed:.3f}s")
                else:
                    error_msg = result.get("error", {}).get("message", "unknown")
                    logger.warning(f"{func.__name__} failed in {elapsed:.3f}s: {error_msg}")
                return result
            except Exception as e:
                elapsed = time.time() - start_time
                logger.error(f"{func.__name__} raised after {elapsed:.3f}s: {e}")
                return error_response("INTERNAL_ERROR", "An unexpected error occurred")

        return wrapper

    return decorator
