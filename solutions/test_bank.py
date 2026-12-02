import random
import threading
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest

from bank import (
    AccountExistsError,
    AccountNotFoundError,
    Bank,
    InsufficientFundsError,
    InvalidAmountError,
)


@pytest.fixture
def bank():
    b = Bank()
    b.open_account("A")
    b.open_account("B")
    return b


# --- phase 1 ---------------------------------------------------------------

def test_new_account_has_zero_balance(bank):
    assert bank.balance("A") == Decimal("0")


def test_cannot_open_twice(bank):
    with pytest.raises(AccountExistsError):
        bank.open_account("A")


def test_deposit_and_withdraw(bank):
    bank.deposit("A", "100.00")
    bank.withdraw("A", "30.50")
    assert bank.balance("A") == Decimal("69.50")


def test_withdraw_more_than_balance_fails_and_keeps_balance(bank):
    bank.deposit("A", "10")
    with pytest.raises(InsufficientFundsError):
        bank.withdraw("A", "10.01")
    assert bank.balance("A") == Decimal("10")


@pytest.mark.parametrize("bad", ["0", "-5", "1.001", "abc", 1.5])
def test_rejects_invalid_amounts(bank, bad):
    with pytest.raises(InvalidAmountError):
        bank.deposit("A", bad)


def test_unknown_account(bank):
    with pytest.raises(AccountNotFoundError):
        bank.deposit("Z", "1")


# --- phase 2 ---------------------------------------------------------------

def test_transfer_moves_money(bank):
    bank.deposit("A", "100")
    bank.transfer("A", "B", "40")
    assert (bank.balance("A"), bank.balance("B")) == (Decimal("60"), Decimal("40"))


def test_failed_transfer_changes_nothing(bank):
    bank.deposit("A", "10")
    with pytest.raises(InsufficientFundsError):
        bank.transfer("A", "B", "20")
    assert (bank.balance("A"), bank.balance("B")) == (Decimal("10"), Decimal("0"))


def test_idempotent_transfer_applied_once(bank):
    bank.deposit("A", "100")
    assert bank.transfer("A", "B", "10", idempotency_key="tx-1") is True
    assert bank.transfer("A", "B", "10", idempotency_key="tx-1") is False
    assert bank.balance("B") == Decimal("10")


def test_concurrent_withdrawals_never_overdraw(bank):
    bank.deposit("A", "100")
    barrier = threading.Barrier(50)

    def attempt(_):
        barrier.wait()
        try:
            bank.withdraw("A", "10")
            return True
        except InsufficientFundsError:
            return False

    with ThreadPoolExecutor(max_workers=50) as pool:
        assert sum(pool.map(attempt, range(50))) == 10
    assert bank.balance("A") == Decimal("0")


def test_concurrent_opposite_transfers_conserve_money_and_do_not_deadlock():
    bank = Bank()
    ids = ["A", "B", "C", "D"]
    for i in ids:
        bank.open_account(i)
        bank.deposit(i, "1000")
    rng = random.Random(1)
    pairs = [tuple(rng.sample(ids, 2)) for _ in range(2000)]

    def move(pair):
        try:
            bank.transfer(pair[0], pair[1], "7")
        except InsufficientFundsError:
            pass

    with ThreadPoolExecutor(max_workers=32) as pool:
        list(pool.map(move, pairs, timeout=10))  # timeout -> a deadlock fails the test

    assert sum(bank.balance(i) for i in ids) == Decimal("4000")
    assert all(bank.balance(i) >= 0 for i in ids)
