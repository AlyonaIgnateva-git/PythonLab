"""Тесты класса Shop без запуска сервера."""

import pytest

from inventory import BusinessError, Shop


def error_code(action, *args):
    with pytest.raises(BusinessError) as info:
        action(*args)
    return info.value.code


def test_reserve_and_cancel():
    shop = Shop({"A": 5})

    shop.reserve("r1", "A", 5)
    assert shop.state() == {"available": {"A": 0}, "active_ids": ["r1"]}

    shop.cancel("r1")
    assert shop.state() == {"available": {"A": 5}, "active_ids": []}


def test_check_order():
    shop = Shop({"A": 5})
    shop.reserve("r1", "A", 1)

    assert error_code(shop.reserve, "r1", "X", 0) == "duplicate_id"
    assert error_code(shop.reserve, "r2", "X", 0) == "unknown_sku"
    assert error_code(shop.reserve, "r2", "A", 0) == "invalid_quantity"
    assert error_code(shop.reserve, "r2", "A", 5) == "insufficient_stock"
    assert shop.state() == {"available": {"A": 4}, "active_ids": ["r1"]}


def test_id_stays_used_after_cancel():
    shop = Shop({"A": 5})
    shop.reserve("r1", "A", 1)
    shop.cancel("r1")

    assert error_code(shop.reserve, "r1", "A", 1) == "duplicate_id"
    assert error_code(shop.cancel, "r1") == "not_active"
