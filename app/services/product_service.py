import logging
from typing import Any

from app.models.product import Product
from app.utils.response import error_response, success_response
from app.utils.service_helpers import service_operation
from app.utils.validation import (
    paginate,
    validate_positive_id,
    validate_positive_number,
    validate_required_string,
)

logger = logging.getLogger(__name__)

# Simulated database
_products_db: dict[int, dict[str, Any]] = {}
_next_product_id = 1


@service_operation(logger)
def create_product(name: str, price: float, category: str) -> dict[str, Any]:
    """Create a new product."""
    global _next_product_id

    if err := validate_required_string(name, "Name"):
        return error_response("VALIDATION_ERROR", err)

    if err := validate_positive_number(price, "Price"):
        return error_response("VALIDATION_ERROR", err)

    if err := validate_required_string(category, "Category"):
        return error_response("VALIDATION_ERROR", err)

    for product_data in _products_db.values():
        if product_data["name"].lower() == name.strip().lower():
            return error_response("DUPLICATE_ERROR", "Product name already exists")

    product_id = _next_product_id
    _next_product_id += 1
    product = Product(
        id=product_id, name=name.strip(), price=round(price, 2), category=category.strip()
    )
    _products_db[product_id] = product.model_dump()
    return success_response(product.model_dump())


@service_operation(logger)
def get_product(product_id: int) -> dict[str, Any]:
    """Get product by ID."""
    if err := validate_positive_id(product_id, "product ID"):
        return error_response("VALIDATION_ERROR", err)

    product_data = _products_db.get(product_id)
    if not product_data:
        return error_response("NOT_FOUND", "Product not found")

    return success_response(product_data)


@service_operation(logger)
def list_products(
    page: int = 1, page_size: int = 10, category: str | None = None
) -> dict[str, Any]:
    """List products with pagination and optional category filter."""
    all_products = list(_products_db.values())
    if category:
        all_products = [p for p in all_products if p["category"] == category]

    page_data, pagination = paginate(all_products, page, page_size)
    return success_response(page_data, pagination=pagination)


@service_operation(logger)
def update_product(
    product_id: int,
    name: str | None = None,
    price: float | None = None,
    category: str | None = None,
) -> dict[str, Any]:
    """Update a product."""
    if err := validate_positive_id(product_id, "product ID"):
        return error_response("VALIDATION_ERROR", err)

    product_data = _products_db.get(product_id)
    if not product_data:
        return error_response("NOT_FOUND", "Product not found")

    if price is not None:
        if err := validate_positive_number(price, "Price"):
            return error_response("VALIDATION_ERROR", err)

    if name:
        product_data["name"] = name.strip()
    if price is not None:
        product_data["price"] = round(price, 2)
    if category:
        product_data["category"] = category.strip()

    _products_db[product_id] = product_data
    return success_response(product_data)


@service_operation(logger)
def delete_product(product_id: int) -> dict[str, Any]:
    """Delete a product."""
    if err := validate_positive_id(product_id, "product ID"):
        return error_response("VALIDATION_ERROR", err)

    product_data = _products_db.get(product_id)
    if not product_data:
        return error_response("NOT_FOUND", "Product not found")

    del _products_db[product_id]
    return success_response({"id": product_id, "deleted": True})
