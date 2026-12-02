import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

from ex02_counter import BoundedCounter, LimitReachedError


def test_increments():
    c = BoundedCounter(limit=3)
    assert c.increment() == 1
    assert c.increment() == 2
    assert c.value == 2


def test_cannot_exceed_limit():
    c = BoundedCounter(limit=1)
    c.increment()
    with pytest.raises(LimitReachedError):
        c.increment()
    assert c.value == 1


def test_decrement_and_floor():
    c = BoundedCounter(limit=2)
    c.increment()
    assert c.decrement() == 0
    with pytest.raises(ValueError):
        c.decrement()


@pytest.mark.parametrize("limit", [0, -1])
def test_invalid_limit(limit):
    with pytest.raises(ValueError):
        BoundedCounter(limit)


def test_concurrent_increments_lose_nothing(widen_race_window):
    c = BoundedCounter(limit=10_000)

    def work(_):
        for _ in range(100):
            c.increment()

    with ThreadPoolExecutor(max_workers=20) as pool:
        list(pool.map(work, range(20), timeout=20))
    assert c.value == 2000


def test_concurrent_increments_respect_limit(widen_race_window):
    c = BoundedCounter(limit=10)
    barrier = threading.Barrier(40)

    def attempt(_):
        barrier.wait()
        try:
            c.increment()
            return True
        except LimitReachedError:
            return False

    with ThreadPoolExecutor(max_workers=40) as pool:
        assert sum(pool.map(attempt, range(40), timeout=10)) == 10
    assert c.value == 10
