import logging
from typing import Any

from app.models.order import Order
from app.utils.response import error_response, success_response
from app.utils.service_helpers import service_operation
from app.utils.validation import paginate, validate_positive_id, validate_positive_number

logger = logging.getLogger(__name__)

# Simulated database
_orders_db: dict[int, dict[str, Any]] = {}
_next_order_id = 1

VALID_ORDER_STATUSES = ["pending", "confirmed", "shipped", "delivered", "cancelled"]


@service_operation(logger)
def create_order(user_id: int, product_id: int, quantity: int, unit_price: float) -> dict[str, Any]:
    """Create a new order."""
    global _next_order_id

    if err := validate_positive_id(user_id, "user ID"):
        return error_response("VALIDATION_ERROR", err)

    if err := validate_positive_id(product_id, "product ID"):
        return error_response("VALIDATION_ERROR", err)

    if quantity < 1:
        return error_response("VALIDATION_ERROR", "Quantity must be at least 1")

    if err := validate_positive_number(unit_price, "Price"):
        return error_response("VALIDATION_ERROR", err)

    order_id = _next_order_id
    _next_order_id += 1
    total_price = round(quantity * unit_price, 2)
    order = Order(
        id=order_id,
        user_id=user_id,
        product_id=product_id,
        quantity=quantity,
        total_price=total_price,
    )
    _orders_db[order_id] = order.model_dump()
    return success_response(order.model_dump())


@service_operation(logger)
def get_order(order_id: int) -> dict[str, Any]:
    """Get order by ID."""
    if err := validate_positive_id(order_id, "order ID"):
        return error_response("VALIDATION_ERROR", err)

    order_data = _orders_db.get(order_id)
    if not order_data:
        return error_response("NOT_FOUND", "Order not found")

    return success_response(order_data)


@service_operation(logger)
def list_orders(page: int = 1, page_size: int = 10, user_id: int | None = None) -> dict[str, Any]:
    """List orders with pagination and optional user filter."""
    all_orders = list(_orders_db.values())
    if user_id:
        all_orders = [o for o in all_orders if o["user_id"] == user_id]

    page_data, pagination = paginate(all_orders, page, page_size)
    return success_response(page_data, pagination=pagination)


@service_operation(logger)
def update_order_status(order_id: int, status: str) -> dict[str, Any]:
    """Update order status."""
    if err := validate_positive_id(order_id, "order ID"):
        return error_response("VALIDATION_ERROR", err)

    if status not in VALID_ORDER_STATUSES:
        return error_response(
            "VALIDATION_ERROR",
            f"Status must be one of: {', '.join(VALID_ORDER_STATUSES)}",
        )

    order_data = _orders_db.get(order_id)
    if not order_data:
        return error_response("NOT_FOUND", "Order not found")

    order_data["status"] = status
    _orders_db[order_id] = order_data
    return success_response(order_data)


@service_operation(logger)
def delete_order(order_id: int) -> dict[str, Any]:
    """Delete an order."""
    if err := validate_positive_id(order_id, "order ID"):
        return error_response("VALIDATION_ERROR", err)

    order_data = _orders_db.get(order_id)
    if not order_data:
        return error_response("NOT_FOUND", "Order not found")

    del _orders_db[order_id]
    return success_response({"id": order_id, "deleted": True})
