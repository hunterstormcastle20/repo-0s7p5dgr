import logging
from typing import Any

from app.models.user import User
from app.utils.response import error_response, success_response
from app.utils.service_helpers import service_operation
from app.utils.validation import (
    paginate,
    validate_email,
    validate_positive_id,
    validate_required_string,
)

logger = logging.getLogger(__name__)

# Simulated database
_users_db: dict[int, dict[str, Any]] = {}
_next_user_id = 1

VALID_ROLES = ["user", "admin", "moderator"]


@service_operation(logger)
def create_user(name: str, email: str, role: str = "user") -> dict[str, Any]:
    """Create a new user."""
    global _next_user_id

    if err := validate_required_string(name, "Name"):
        return error_response("VALIDATION_ERROR", err)

    if not validate_email(email):
        return error_response("VALIDATION_ERROR", "Invalid email format")

    if role not in VALID_ROLES:
        return error_response(
            "VALIDATION_ERROR",
            f"Role must be one of: {', '.join(VALID_ROLES)}",
        )

    normalized_email = email.lower()
    for user_data in _users_db.values():
        if user_data["email"] == normalized_email:
            return error_response("DUPLICATE_ERROR", "Email already exists")

    user_id = _next_user_id
    _next_user_id += 1
    user = User(id=user_id, name=name.strip(), email=normalized_email, role=role)
    _users_db[user_id] = user.model_dump()
    return success_response(user.model_dump())


@service_operation(logger)
def get_user(user_id: int) -> dict[str, Any]:
    """Get user by ID."""
    if err := validate_positive_id(user_id, "user ID"):
        return error_response("VALIDATION_ERROR", err)

    user_data = _users_db.get(user_id)
    if not user_data:
        return error_response("NOT_FOUND", "User not found")

    return success_response(user_data)


@service_operation(logger)
def list_users(page: int = 1, page_size: int = 10) -> dict[str, Any]:
    """List users with pagination."""
    all_users = list(_users_db.values())
    page_data, pagination = paginate(all_users, page, page_size)
    return success_response(page_data, pagination=pagination)


@service_operation(logger)
def update_user(user_id: int, name: str | None = None, email: str | None = None) -> dict[str, Any]:
    """Update a user."""
    if err := validate_positive_id(user_id, "user ID"):
        return error_response("VALIDATION_ERROR", err)

    user_data = _users_db.get(user_id)
    if not user_data:
        return error_response("NOT_FOUND", "User not found")

    if email and not validate_email(email):
        return error_response("VALIDATION_ERROR", "Invalid email format")

    if name:
        user_data["name"] = name.strip()
    if email:
        user_data["email"] = email.lower()

    _users_db[user_id] = user_data
    return success_response(user_data)


@service_operation(logger)
def delete_user(user_id: int) -> dict[str, Any]:
    """Delete a user."""
    if err := validate_positive_id(user_id, "user ID"):
        return error_response("VALIDATION_ERROR", err)

    user_data = _users_db.get(user_id)
    if not user_data:
        return error_response("NOT_FOUND", "User not found")

    del _users_db[user_id]
    return success_response({"id": user_id, "deleted": True})
