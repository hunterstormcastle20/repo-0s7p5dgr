"""Shared validation utilities.

Reusable validators for common input patterns across services.
"""

import re

EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")

DEFAULT_PAGE_SIZE = 10
MAX_PAGE_SIZE = 100


def validate_email(email: str) -> bool:
    """Validate email format."""
    return bool(EMAIL_PATTERN.match(email))


def validate_pagination(page: int, page_size: int) -> tuple[int, int]:
    """Validate and normalize pagination parameters.

    Clamps page to >= 1 and page_size to [1, MAX_PAGE_SIZE].
    """
    page = max(1, page)
    page_size = max(1, min(page_size, MAX_PAGE_SIZE))
    return page, page_size


def validate_positive_id(value: int, field_name: str = "ID") -> str | None:
    """Return an error message if value is not a positive integer, else None."""
    if value < 1:
        return f"Invalid {field_name}"
    return None


def validate_required_string(value: str | None, field_name: str = "field") -> str | None:
    """Return an error message if value is empty/blank, else None."""
    if not value or not value.strip():
        return f"{field_name} is required"
    return None


def validate_positive_number(value: float, field_name: str = "value") -> str | None:
    """Return an error message if value is not positive, else None."""
    if value <= 0:
        return f"{field_name} must be positive"
    return None


def paginate(items: list, page: int, page_size: int) -> tuple[list, dict]:
    """Slice a list by page/page_size and return (page_items, pagination_meta)."""
    page, page_size = validate_pagination(page, page_size)
    total = len(items)
    start = (page - 1) * page_size
    end = start + page_size
    return items[start:end], {
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": (total + page_size - 1) // page_size if total > 0 else 0,
    }
