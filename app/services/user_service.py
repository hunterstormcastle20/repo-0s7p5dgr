import logging
import re
import time
from datetime import datetime, timezone
from typing import Any

from app.models.user import User

logger = logging.getLogger(__name__)

# Simulated database
_users_db: dict[int, dict[str, Any]] = {}


def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(pattern, email):
        return False
    return True


def validate_pagination(page: int, page_size: int) -> tuple[int, int]:
    """Validate and normalize pagination parameters."""
    if page < 1:
        page = 1
    if page_size < 1:
        page_size = 10
    if page_size > 100:
        page_size = 100
    return page, page_size


def create_user(name: str, email: str, role: str = "user") -> dict[str, Any]:
    """Create a new user."""
    start_time = time.time()
    try:
        # Validate input
        if not name or not name.strip():
            logger.warning("User creation failed: empty name")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Name is required"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        if not validate_email(email):
            logger.warning(f"User creation failed: invalid email {email}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Invalid email format"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        # Check for duplicate email
        for user_data in _users_db.values():
            if user_data["email"] == email:
                logger.warning(f"User creation failed: duplicate email {email}")
                return {
                    "success": False,
                    "error": {"code": "DUPLICATE_ERROR", "message": "Email already exists"},
                    "data": None,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }

        # Create user
        user_id = len(_users_db) + 1
        user = User(id=user_id, name=name.strip(), email=email.lower(), role=role)
        _users_db[user_id] = user.model_dump()

        elapsed = time.time() - start_time
        logger.info(f"User created successfully in {elapsed:.3f}s: {user_id}")

        return {
            "success": True,
            "error": None,
            "data": user.model_dump(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"User creation failed after {elapsed:.3f}s: {e}")
        return {
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": str(e)},
            "data": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


def get_user(user_id: int) -> dict[str, Any]:
    """Get user by ID."""
    start_time = time.time()
    try:
        if user_id < 1:
            logger.warning(f"Get user failed: invalid id {user_id}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Invalid user ID"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        user_data = _users_db.get(user_id)
        if not user_data:
            logger.warning(f"Get user failed: not found {user_id}")
            return {
                "success": False,
                "error": {"code": "NOT_FOUND", "message": "User not found"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        elapsed = time.time() - start_time
        logger.info(f"User retrieved in {elapsed:.3f}s: {user_id}")

        return {
            "success": True,
            "error": None,
            "data": user_data,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"Get user failed after {elapsed:.3f}s: {e}")
        return {
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": str(e)},
            "data": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


def list_users(page: int = 1, page_size: int = 10) -> dict[str, Any]:
    """List users with pagination."""
    start_time = time.time()
    try:
        page, page_size = validate_pagination(page, page_size)

        all_users = list(_users_db.values())
        total = len(all_users)
        start = (page - 1) * page_size
        end = start + page_size
        page_data = all_users[start:end]

        elapsed = time.time() - start_time
        logger.info(f"Users listed in {elapsed:.3f}s: page={page}, count={len(page_data)}")

        return {
            "success": True,
            "error": None,
            "data": page_data,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (total + page_size - 1) // page_size,
            },
        }

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"List users failed after {elapsed:.3f}s: {e}")
        return {
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": str(e)},
            "data": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


def update_user(user_id: int, name: str | None = None, email: str | None = None) -> dict[str, Any]:
    """Update a user."""
    start_time = time.time()
    try:
        if user_id < 1:
            logger.warning(f"Update user failed: invalid id {user_id}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Invalid user ID"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        user_data = _users_db.get(user_id)
        if not user_data:
            logger.warning(f"Update user failed: not found {user_id}")
            return {
                "success": False,
                "error": {"code": "NOT_FOUND", "message": "User not found"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        if email and not validate_email(email):
            logger.warning(f"Update user failed: invalid email {email}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Invalid email format"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        if name:
            user_data["name"] = name.strip()
        if email:
            user_data["email"] = email.lower()

        _users_db[user_id] = user_data

        elapsed = time.time() - start_time
        logger.info(f"User updated in {elapsed:.3f}s: {user_id}")

        return {
            "success": True,
            "error": None,
            "data": user_data,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"Update user failed after {elapsed:.3f}s: {e}")
        return {
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": str(e)},
            "data": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


def delete_user(user_id: int) -> dict[str, Any]:
    """Delete a user."""
    start_time = time.time()
    try:
        if user_id < 1:
            logger.warning(f"Delete user failed: invalid id {user_id}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Invalid user ID"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        user_data = _users_db.get(user_id)
        if not user_data:
            logger.warning(f"Delete user failed: not found {user_id}")
            return {
                "success": False,
                "error": {"code": "NOT_FOUND", "message": "User not found"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        del _users_db[user_id]

        elapsed = time.time() - start_time
        logger.info(f"User deleted in {elapsed:.3f}s: {user_id}")

        return {
            "success": True,
            "error": None,
            "data": {"id": user_id, "deleted": True},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"Delete user failed after {elapsed:.3f}s: {e}")
        return {
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": str(e)},
            "data": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
