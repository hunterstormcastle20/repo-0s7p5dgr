"""Tests for refactored service modules."""

import app.services.order_service as order_mod
import app.services.product_service as product_mod
import app.services.user_service as user_mod
from app.services.order_service import (
    _orders_db,
    create_order,
    delete_order,
    get_order,
    list_orders,
    update_order_status,
)
from app.services.product_service import (
    _products_db,
    create_product,
    delete_product,
    get_product,
    list_products,
    update_product,
)
from app.services.user_service import (
    _users_db,
    create_user,
    delete_user,
    get_user,
    list_users,
    update_user,
)


class TestUserService:
    def setup_method(self):
        _users_db.clear()
        user_mod._next_user_id = 1

    def test_create_user_success(self):
        result = create_user("Alice", "alice@example.com")
        assert result["success"] is True
        assert result["data"]["name"] == "Alice"
        assert result["data"]["email"] == "alice@example.com"

    def test_create_user_invalid_email(self):
        result = create_user("Alice", "not-an-email")
        assert result["success"] is False
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_create_user_empty_name(self):
        result = create_user("", "alice@example.com")
        assert result["success"] is False
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_create_user_duplicate_email(self):
        create_user("Alice", "alice@example.com")
        result = create_user("Bob", "alice@example.com")
        assert result["success"] is False
        assert result["error"]["code"] == "DUPLICATE_ERROR"

    def test_get_user_success(self):
        create_user("Alice", "alice@example.com")
        result = get_user(1)
        assert result["success"] is True
        assert result["data"]["name"] == "Alice"

    def test_get_user_not_found(self):
        result = get_user(999)
        assert result["success"] is False
        assert result["error"]["code"] == "NOT_FOUND"

    def test_get_user_invalid_id(self):
        result = get_user(0)
        assert result["success"] is False
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_list_users(self):
        create_user("Alice", "alice@example.com")
        create_user("Bob", "bob@example.com")
        result = list_users()
        assert result["success"] is True
        assert len(result["data"]) == 2
        assert "pagination" in result

    def test_update_user(self):
        create_user("Alice", "alice@example.com")
        result = update_user(1, name="Alicia")
        assert result["success"] is True
        assert result["data"]["name"] == "Alicia"

    def test_delete_user(self):
        create_user("Alice", "alice@example.com")
        result = delete_user(1)
        assert result["success"] is True
        assert result["data"]["deleted"] is True


class TestProductService:
    def setup_method(self):
        _products_db.clear()
        product_mod._next_product_id = 1

    def test_create_product_success(self):
        result = create_product("Widget", 9.99, "gadgets")
        assert result["success"] is True
        assert result["data"]["name"] == "Widget"
        assert result["data"]["price"] == 9.99

    def test_create_product_invalid_price(self):
        result = create_product("Widget", -1.0, "gadgets")
        assert result["success"] is False
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_create_product_empty_name(self):
        result = create_product("", 9.99, "gadgets")
        assert result["success"] is False

    def test_create_product_duplicate_name(self):
        create_product("Widget", 9.99, "gadgets")
        result = create_product("widget", 19.99, "gadgets")
        assert result["success"] is False
        assert result["error"]["code"] == "DUPLICATE_ERROR"

    def test_get_product(self):
        create_product("Widget", 9.99, "gadgets")
        result = get_product(1)
        assert result["success"] is True

    def test_list_products_with_filter(self):
        create_product("Widget", 9.99, "gadgets")
        create_product("Gizmo", 19.99, "electronics")
        result = list_products(category="gadgets")
        assert result["success"] is True
        assert len(result["data"]) == 1

    def test_update_product(self):
        create_product("Widget", 9.99, "gadgets")
        result = update_product(1, price=12.99)
        assert result["success"] is True
        assert result["data"]["price"] == 12.99

    def test_delete_product(self):
        create_product("Widget", 9.99, "gadgets")
        result = delete_product(1)
        assert result["success"] is True


class TestOrderService:
    def setup_method(self):
        _orders_db.clear()
        order_mod._next_order_id = 1

    def test_create_order_success(self):
        result = create_order(1, 1, 2, 9.99)
        assert result["success"] is True
        assert result["data"]["total_price"] == 19.98

    def test_create_order_invalid_user_id(self):
        result = create_order(0, 1, 2, 9.99)
        assert result["success"] is False
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_create_order_invalid_quantity(self):
        result = create_order(1, 1, 0, 9.99)
        assert result["success"] is False

    def test_get_order(self):
        create_order(1, 1, 2, 9.99)
        result = get_order(1)
        assert result["success"] is True

    def test_list_orders_with_user_filter(self):
        create_order(1, 1, 2, 9.99)
        create_order(2, 1, 1, 5.00)
        result = list_orders(user_id=1)
        assert result["success"] is True
        assert len(result["data"]) == 1

    def test_update_order_status(self):
        create_order(1, 1, 2, 9.99)
        result = update_order_status(1, "shipped")
        assert result["success"] is True
        assert result["data"]["status"] == "shipped"

    def test_update_order_status_invalid(self):
        create_order(1, 1, 2, 9.99)
        result = update_order_status(1, "invalid_status")
        assert result["success"] is False

    def test_delete_order(self):
        create_order(1, 1, 2, 9.99)
        result = delete_order(1)
        assert result["success"] is True
