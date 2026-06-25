import logging
import re
import time
from datetime import datetime, timezone
from typing import Any

from app.models.product import Product

logger = logging.getLogger(__name__)

# Simulated database
_products_db: dict[int, dict[str, Any]] = {}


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


def validate_price(price: float) -> bool:
    """Validate price is positive."""
    return price > 0


def create_product(name: str, price: float, category: str) -> dict[str, Any]:
    """Create a new product."""
    start_time = time.time()
    try:
        # Validate input
        if not name or not name.strip():
            logger.warning("Product creation failed: empty name")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Name is required"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        if not validate_price(price):
            logger.warning(f"Product creation failed: invalid price {price}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Price must be positive"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        if not category or not category.strip():
            logger.warning("Product creation failed: empty category")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Category is required"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        # Check for duplicate name
        for product_data in _products_db.values():
            if product_data["name"].lower() == name.strip().lower():
                logger.warning(f"Product creation failed: duplicate name {name}")
                return {
                    "success": False,
                    "error": {"code": "DUPLICATE_ERROR", "message": "Product name already exists"},
                    "data": None,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }

        # Create product
        product_id = len(_products_db) + 1
        product = Product(
            id=product_id, name=name.strip(), price=round(price, 2), category=category.strip()
        )
        _products_db[product_id] = product.model_dump()

        elapsed = time.time() - start_time
        logger.info(f"Product created successfully in {elapsed:.3f}s: {product_id}")

        return {
            "success": True,
            "error": None,
            "data": product.model_dump(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"Product creation failed after {elapsed:.3f}s: {e}")
        return {
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": str(e)},
            "data": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


def get_product(product_id: int) -> dict[str, Any]:
    """Get product by ID."""
    start_time = time.time()
    try:
        if product_id < 1:
            logger.warning(f"Get product failed: invalid id {product_id}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Invalid product ID"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        product_data = _products_db.get(product_id)
        if not product_data:
            logger.warning(f"Get product failed: not found {product_id}")
            return {
                "success": False,
                "error": {"code": "NOT_FOUND", "message": "Product not found"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        elapsed = time.time() - start_time
        logger.info(f"Product retrieved in {elapsed:.3f}s: {product_id}")

        return {
            "success": True,
            "error": None,
            "data": product_data,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"Get product failed after {elapsed:.3f}s: {e}")
        return {
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": str(e)},
            "data": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


def list_products(
    page: int = 1, page_size: int = 10, category: str | None = None
) -> dict[str, Any]:
    """List products with pagination and optional category filter."""
    start_time = time.time()
    try:
        page, page_size = validate_pagination(page, page_size)

        all_products = list(_products_db.values())
        if category:
            all_products = [p for p in all_products if p["category"] == category]

        total = len(all_products)
        start = (page - 1) * page_size
        end = start + page_size
        page_data = all_products[start:end]

        elapsed = time.time() - start_time
        logger.info(f"Products listed in {elapsed:.3f}s: page={page}, count={len(page_data)}")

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
        logger.error(f"List products failed after {elapsed:.3f}s: {e}")
        return {
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": str(e)},
            "data": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


def update_product(
    product_id: int,
    name: str | None = None,
    price: float | None = None,
    category: str | None = None,
) -> dict[str, Any]:
    """Update a product."""
    start_time = time.time()
    try:
        if product_id < 1:
            logger.warning(f"Update product failed: invalid id {product_id}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Invalid product ID"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        product_data = _products_db.get(product_id)
        if not product_data:
            logger.warning(f"Update product failed: not found {product_id}")
            return {
                "success": False,
                "error": {"code": "NOT_FOUND", "message": "Product not found"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        if price is not None and not validate_price(price):
            logger.warning(f"Update product failed: invalid price {price}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Price must be positive"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        if name:
            product_data["name"] = name.strip()
        if price is not None:
            product_data["price"] = round(price, 2)
        if category:
            product_data["category"] = category.strip()

        _products_db[product_id] = product_data

        elapsed = time.time() - start_time
        logger.info(f"Product updated in {elapsed:.3f}s: {product_id}")

        return {
            "success": True,
            "error": None,
            "data": product_data,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"Update product failed after {elapsed:.3f}s: {e}")
        return {
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": str(e)},
            "data": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


def delete_product(product_id: int) -> dict[str, Any]:
    """Delete a product."""
    start_time = time.time()
    try:
        if product_id < 1:
            logger.warning(f"Delete product failed: invalid id {product_id}")
            return {
                "success": False,
                "error": {"code": "VALIDATION_ERROR", "message": "Invalid product ID"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        product_data = _products_db.get(product_id)
        if not product_data:
            logger.warning(f"Delete product failed: not found {product_id}")
            return {
                "success": False,
                "error": {"code": "NOT_FOUND", "message": "Product not found"},
                "data": None,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        del _products_db[product_id]

        elapsed = time.time() - start_time
        logger.info(f"Product deleted in {elapsed:.3f}s: {product_id}")

        return {
            "success": True,
            "error": None,
            "data": {"id": product_id, "deleted": True},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"Delete product failed after {elapsed:.3f}s: {e}")
        return {
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": str(e)},
            "data": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
