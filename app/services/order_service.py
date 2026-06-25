import logging
import re
import time
from datetime import datetime, timezone
from typing import Any

from app.models.order import Order

logger = logging.getLogger(__name__)

# Simulated database
_orders_db: dict[int, dict[str, Any]] = {}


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


def create_order(user_id: int, product_id: int, quantity: int, unit_price: float) -> dict[str, Any]:
    """Create a new order."""
    start_time = time.time()
    try:
        # Validate input
        if user_id < 1:
            logger.warning(f"Order creation failed: invalid user_id {user_id}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Invalid user ID"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        if product_id < 1:
            logger.warning(f"Order creation failed: invalid product_id {product_id}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Invalid product ID"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        if quantity < 1:
            logger.warning(f"Order creation failed: invalid quantity {quantity}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Quantity must be at least 1"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        if unit_price <= 0:
            logger.warning(f"Order creation failed: invalid price {unit_price}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Price must be positive"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        # Create order
        order_id = len(_orders_db) + 1
        total_price = round(quantity * unit_price, 2)
        order = Order(
            id=order_id,
            user_id=user_id,
            product_id=product_id,
            quantity=quantity,
            total_price=total_price,
        )
        _orders_db[order_id] = order.model_dump()

        elapsed = time.time() - start_time
        logger.info(f"Order created successfully in {elapsed:.3f}s: {order_id}")

        return {
            "success": True,
            "error": None,
            "data": order.model_dump(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"Order creation failed after {elapsed:.3f}s: {e}")
        return {
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": str(e)},
            "data": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


def get_order(order_id: int) -> dict[str, Any]:
    """Get order by ID."""
    start_time = time.time()
    try:
        if order_id < 1:
            logger.warning(f"Get order failed: invalid id {order_id}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Invalid order ID"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        order_data = _orders_db.get(order_id)
        if not order_data:
            logger.warning(f"Get order failed: not found {order_id}")
            return {
                "success": False,
                "error": {"code": "NOT_FOUND", "message": "Order not found"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        elapsed = time.time() - start_time
        logger.info(f"Order retrieved in {elapsed:.3f}s: {order_id}")

        return {
            "success": True,
            "error": None,
            "data": order_data,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"Get order failed after {elapsed:.3f}s: {e}")
        return {
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": str(e)},
            "data": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


def list_orders(page: int = 1, page_size: int = 10, user_id: int | None = None) -> dict[str, Any]:
    """List orders with pagination and optional user filter."""
    start_time = time.time()
    try:
        page, page_size = validate_pagination(page, page_size)

        all_orders = list(_orders_db.values())
        if user_id:
            all_orders = [o for o in all_orders if o["user_id"] == user_id]

        total = len(all_orders)
        start = (page - 1) * page_size
        end = start + page_size
        page_data = all_orders[start:end]

        elapsed = time.time() - start_time
        logger.info(f"Orders listed in {elapsed:.3f}s: page={page}, count={len(page_data)}")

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
        logger.error(f"List orders failed after {elapsed:.3f}s: {e}")
        return {
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": str(e)},
            "data": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


def update_order_status(order_id: int, status: str) -> dict[str, Any]:
    """Update order status."""
    start_time = time.time()
    try:
        if order_id < 1:
            logger.warning(f"Update order failed: invalid id {order_id}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Invalid order ID"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        valid_statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
        if status not in valid_statuses:
            logger.warning(f"Update order failed: invalid status {status}")
            return {
                "success": False,
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": f"Status must be one of: {', '.join(valid_statuses)}",
                },
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        order_data = _orders_db.get(order_id)
        if not order_data:
            logger.warning(f"Update order failed: not found {order_id}")
            return {
                "success": False,
                "error": {"code": "NOT_FOUND", "message": "Order not found"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        order_data["status"] = status
        _orders_db[order_id] = order_data

        elapsed = time.time() - start_time
        logger.info(f"Order updated in {elapsed:.3f}s: {order_id}")

        return {
            "success": True,
            "error": None,
            "data": order_data,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"Update order failed after {elapsed:.3f}s: {e}")
        return {
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": str(e)},
            "data": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


def delete_order(order_id: int) -> dict[str, Any]:
    """Delete an order."""
    start_time = time.time()
    try:
        if order_id < 1:
            logger.warning(f"Delete order failed: invalid id {order_id}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Invalid order ID"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        order_data = _orders_db.get(order_id)
        if not order_data:
            logger.warning(f"Delete order failed: not found {order_id}")
            return {
                "success": False,
                "error": {"code": "NOT_FOUND", "message": "Order not found"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        del _orders_db[order_id]

        elapsed = time.time() - start_time
        logger.info(f"Order deleted in {elapsed:.3f}s: {order_id}")

        return {
            "success": True,
            "error": None,
            "data": {"id": order_id, "deleted": True},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"Delete order failed after {elapsed:.3f}s: {e}")
        return {
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": str(e)},
            "data": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
