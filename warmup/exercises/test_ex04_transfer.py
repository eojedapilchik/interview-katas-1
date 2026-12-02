import random
import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

from ex04_transfer import Account, Bank, InsufficientFundsError


@pytest.fixture
def bank():
    return Bank([Account("A", 1000), Account("B", 1000), Account("C", 1000)])


def test_transfer(bank):
    bank.transfer("A", "B", 300)
    assert bank.accounts["A"].balance == 700
    assert bank.accounts["B"].balance == 1300


def test_insufficient_funds_changes_nothing(bank):
    with pytest.raises(InsufficientFundsError):
        bank.transfer("A", "B", 1001)
    assert bank.total() == 3000 and bank.accounts["A"].balance == 1000


@pytest.mark.parametrize("src,dst,amount", [("A", "A", 1), ("A", "B", 0), ("A", "B", -5)])
def test_invalid_transfers(bank, src, dst, amount):
    with pytest.raises(ValueError):
        bank.transfer(src, dst, amount)


def test_unknown_account(bank):
    with pytest.raises(KeyError):
        bank.transfer("A", "Z", 1)


def test_uses_per_account_locks_not_a_global_one(bank):
    """While A is locked by someone else, a B->C transfer must still go through."""
    bank.accounts["A"].lock.acquire()
    try:
        t = threading.Thread(target=bank.transfer, args=("B", "C", 10))
        t.start()
        t.join(timeout=1)
        assert not t.is_alive(), "B->C blocked on A's lock: are you using a global lock?"
    finally:
        bank.accounts["A"].lock.release()


def test_concurrent_withdrawals_from_one_account_never_overdraw(widen_race_window):
    bank = Bank([Account("A", 100), Account("B", 0)])
    barrier = threading.Barrier(50)

    def attempt(_):
        barrier.wait()
        try:
            bank.transfer("A", "B", 10)
            return True
        except InsufficientFundsError:
            return False

    with ThreadPoolExecutor(max_workers=50) as pool:
        assert sum(pool.map(attempt, range(50), timeout=10)) == 10
    assert bank.accounts["A"].balance == 0
    assert bank.accounts["B"].balance == 100


def test_opposite_transfers_do_not_deadlock_and_conserve_money(bank, widen_race_window):
    rng = random.Random(7)
    ids = list(bank.accounts)
    pairs = [tuple(rng.sample(ids, 2)) for _ in range(3000)]

    def move(pair):
        try:
            bank.transfer(pair[0], pair[1], rng.randint(1, 50))
        except InsufficientFundsError:
            pass

    with ThreadPoolExecutor(max_workers=24) as pool:
        list(pool.map(move, pairs, timeout=20))  # deadlock -> TimeoutError -> test fails

    assert bank.total() == 3000
    assert all(a.balance >= 0 for a in bank.accounts.values())
