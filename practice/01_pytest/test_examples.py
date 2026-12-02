from decimal import Decimal

import pytest


def deposit(balance, amount):
    if amount <= 0:
        raise ValueError("amount must be positive")
    return balance + amount


@pytest.fixture
def opening_balance():
    return Decimal("1.00")


def test_deposit_increases_balance(opening_balance):
    assert deposit(opening_balance, Decimal("0.10")) == Decimal("1.10")


@pytest.mark.parametrize("amount", [Decimal("0"), Decimal("-1")])
def test_rejects_non_positive(opening_balance, amount):
    with pytest.raises(ValueError):
        deposit(opening_balance, amount)
