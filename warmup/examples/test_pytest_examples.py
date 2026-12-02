"""Runnable versions of everything in 01_pytest.md. Run: pytest warmup/examples -v"""
import random
from decimal import Decimal
from unittest.mock import ANY, Mock

import pytest


# --- tiny code under test ----------------------------------------------------

class WalletError(Exception):
    pass


class InsufficientFunds(WalletError):
    pass


class Wallet:
    def __init__(self, clock=None):
        self.balance = Decimal("0")
        self._clock = clock or (lambda: 0.0)
        self.frozen_until = None

    def deposit(self, amount):
        amount = Decimal(amount)
        if amount <= 0:
            raise ValueError("amount must be positive")
        self.balance += amount

    def withdraw(self, amount):
        amount = Decimal(amount)
        if self.frozen_until is not None and self._clock() < self.frozen_until:
            raise WalletError("frozen")
        if amount > self.balance:
            raise InsufficientFunds(str(amount))
        self.balance -= amount

    def freeze(self, seconds):
        self.frozen_until = self._clock() + seconds


class FakeClock:
    def __init__(self, now=0.0):
        self.now = now

    def __call__(self):
        return self.now


# --- fixtures ----------------------------------------------------------------

@pytest.fixture
def wallet():
    w = Wallet()
    w.deposit("100")
    return w


@pytest.fixture
def clock():
    return FakeClock(now=1000.0)


# --- tests -------------------------------------------------------------------

def test_withdraw_reduces_balance(wallet):
    wallet.withdraw("30")

    assert wallet.balance == Decimal("70")


def test_cannot_withdraw_more_than_balance(wallet):
    with pytest.raises(InsufficientFunds):
        wallet.withdraw("100.01")
    assert wallet.balance == Decimal("100")  # nothing changed


def test_subclass_is_caught_by_base_exception(wallet):
    with pytest.raises(WalletError):
        wallet.withdraw("1000")


def test_match_on_message():
    with pytest.raises(ValueError, match="positive"):
        Wallet().deposit("-1")


def test_inspect_exception(wallet):
    with pytest.raises(InsufficientFunds) as exc_info:
        wallet.withdraw("500")
    assert exc_info.value.args[0] == "500"


@pytest.mark.parametrize("amount", ["0", "-5", "-0.01"])
def test_rejects_non_positive_deposit(amount):
    with pytest.raises(ValueError):
        Wallet().deposit(amount)


@pytest.mark.parametrize(
    "deposits, expected",
    [(["1", "2"], "3"), (["0.1", "0.2"], "0.3")],
    ids=["integers", "decimals-no-float-error"],
)
def test_sum_of_deposits(deposits, expected):
    w = Wallet()
    for d in deposits:
        w.deposit(d)
    assert w.balance == Decimal(expected)


def test_float_is_why_we_use_decimal():
    assert 0.1 + 0.2 != 0.3
    assert Decimal("0.1") + Decimal("0.2") == Decimal("0.3")


def test_freeze_expires_with_fake_clock(clock):
    w = Wallet(clock=clock)
    w.deposit("10")
    w.freeze(seconds=60)

    with pytest.raises(WalletError, match="frozen"):
        w.withdraw("1")

    clock.now += 60
    w.withdraw("1")
    assert w.balance == Decimal("9")


def test_seeded_random_is_deterministic():
    a = random.Random(42)
    b = random.Random(42)
    assert [a.randint(0, 100) for _ in range(5)] == [b.randint(0, 100) for _ in range(5)]


def test_monkeypatch_attribute(monkeypatch):
    import time

    monkeypatch.setattr(time, "time", lambda: 123.0)  # restored automatically after the test
    assert time.time() == 123.0


def test_mock_external_boundary():
    notifier = Mock()
    notifier.send("ana", "your booking is confirmed")
    notifier.send.assert_called_once_with("ana", ANY)


def test_tmp_path(tmp_path):
    f = tmp_path / "out.txt"
    f.write_text("hello")
    assert f.read_text() == "hello"
