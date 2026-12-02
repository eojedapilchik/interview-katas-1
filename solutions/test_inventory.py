import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

from inventory import DuplicateOrderError, InsufficientStockError, Inventory


@pytest.fixture
def inv():
    i = Inventory()
    i.add_stock("apple", 10)
    i.add_stock("pear", 5)
    return i


# --- phase 1 ---------------------------------------------------------------

def test_add_and_query(inv):
    assert inv.available("apple") == 10
    assert inv.available("unknown") == 0


def test_remove_stock(inv):
    inv.remove_stock("apple", 3)
    assert inv.available("apple") == 7


def test_cannot_remove_more_than_available(inv):
    with pytest.raises(InsufficientStockError):
        inv.remove_stock("apple", 11)


@pytest.mark.parametrize("bad", [0, -1, 1.5, True])
def test_rejects_invalid_qty(inv, bad):
    with pytest.raises(ValueError):
        inv.add_stock("apple", bad)


# --- phase 2 ---------------------------------------------------------------

def test_reserve_reduces_available(inv):
    inv.reserve("o1", {"apple": 4, "pear": 5})
    assert (inv.available("apple"), inv.available("pear")) == (6, 0)


def test_reserve_is_all_or_nothing(inv):
    with pytest.raises(InsufficientStockError):
        inv.reserve("o1", {"apple": 4, "pear": 6})
    assert (inv.available("apple"), inv.available("pear")) == (10, 5)


def test_reserved_stock_cannot_be_removed(inv):
    inv.reserve("o1", {"apple": 8})
    with pytest.raises(InsufficientStockError):
        inv.remove_stock("apple", 3)


def test_duplicate_order_rejected(inv):
    inv.reserve("o1", {"apple": 1})
    with pytest.raises(DuplicateOrderError):
        inv.reserve("o1", {"apple": 1})


def test_release_is_idempotent(inv):
    inv.reserve("o1", {"apple": 4})
    assert inv.release("o1") is True
    assert inv.release("o1") is False
    assert inv.available("apple") == 10


def test_concurrent_orders_never_oversell(inv):
    barrier = threading.Barrier(40)

    def attempt(i):
        barrier.wait()
        try:
            inv.reserve(f"o{i}", {"apple": 1, "pear": 1})
            return True
        except InsufficientStockError:
            return False

    with ThreadPoolExecutor(max_workers=40) as pool:
        assert sum(pool.map(attempt, range(40))) == 5  # pear is the bottleneck
    assert (inv.available("apple"), inv.available("pear")) == (5, 0)
