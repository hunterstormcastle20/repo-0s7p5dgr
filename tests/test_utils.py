"""Tests for shared utility modules."""

import logging

from app.utils.response import error_response, success_response
from app.utils.service_helpers import service_operation
from app.utils.validation import (
    paginate,
    validate_email,
    validate_pagination,
    validate_positive_id,
    validate_positive_number,
    validate_required_string,
)


class TestResponse:
    def test_success_response(self):
        result = success_response({"id": 1, "name": "test"})
        assert result["success"] is True
        assert result["error"] is None
        assert result["data"] == {"id": 1, "name": "test"}
        assert "timestamp" in result

    def test_success_response_with_extras(self):
        result = success_response([1, 2, 3], pagination={"page": 1, "total": 3})
        assert result["success"] is True
        assert result["data"] == [1, 2, 3]
        assert result["pagination"] == {"page": 1, "total": 3}

    def test_error_response(self):
        result = error_response("NOT_FOUND", "Item not found")
        assert result["success"] is False
        assert result["error"]["code"] == "NOT_FOUND"
        assert result["error"]["message"] == "Item not found"
        assert result["data"] is None
        assert "timestamp" in result


class TestValidation:
    def test_validate_email_valid(self):
        assert validate_email("user@example.com") is True
        assert validate_email("name.last+tag@sub.domain.org") is True

    def test_validate_email_invalid(self):
        assert validate_email("") is False
        assert validate_email("not-an-email") is False
        assert validate_email("@missing-local.com") is False
        assert validate_email("missing-domain@") is False

    def test_validate_pagination_defaults(self):
        assert validate_pagination(1, 10) == (1, 10)

    def test_validate_pagination_clamps_low(self):
        assert validate_pagination(0, 0) == (1, 1)
        assert validate_pagination(-5, -10) == (1, 1)

    def test_validate_pagination_clamps_high(self):
        assert validate_pagination(1, 200) == (1, 100)

    def test_validate_positive_id_valid(self):
        assert validate_positive_id(1) is None
        assert validate_positive_id(999) is None

    def test_validate_positive_id_invalid(self):
        assert validate_positive_id(0) is not None
        assert validate_positive_id(-1) is not None

    def test_validate_required_string_valid(self):
        assert validate_required_string("hello", "Name") is None

    def test_validate_required_string_invalid(self):
        assert validate_required_string("", "Name") is not None
        assert validate_required_string("   ", "Name") is not None
        assert validate_required_string(None, "Name") is not None

    def test_validate_positive_number_valid(self):
        assert validate_positive_number(1.0) is None
        assert validate_positive_number(0.01) is None

    def test_validate_positive_number_invalid(self):
        assert validate_positive_number(0) is not None
        assert validate_positive_number(-5.0) is not None

    def test_paginate_basic(self):
        items = list(range(25))
        page_data, meta = paginate(items, 1, 10)
        assert page_data == list(range(10))
        assert meta["page"] == 1
        assert meta["page_size"] == 10
        assert meta["total"] == 25
        assert meta["total_pages"] == 3

    def test_paginate_last_page(self):
        items = list(range(25))
        page_data, meta = paginate(items, 3, 10)
        assert page_data == list(range(20, 25))
        assert meta["total_pages"] == 3

    def test_paginate_empty(self):
        page_data, meta = paginate([], 1, 10)
        assert page_data == []
        assert meta["total"] == 0
        assert meta["total_pages"] == 0


class TestServiceHelpers:
    def test_service_operation_success(self):
        test_logger = logging.getLogger("test")

        @service_operation(test_logger)
        def my_func():
            return success_response({"result": "ok"})

        result = my_func()
        assert result["success"] is True
        assert result["data"] == {"result": "ok"}

    def test_service_operation_catches_exception(self):
        test_logger = logging.getLogger("test")

        @service_operation(test_logger)
        def failing_func():
            raise ValueError("something went wrong")

        result = failing_func()
        assert result["success"] is False
        assert result["error"]["code"] == "INTERNAL_ERROR"
        assert result["error"]["message"] == "An unexpected error occurred"
