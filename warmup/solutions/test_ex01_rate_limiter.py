"""One way to write exercise 01's tests."""
import pytest

from ex01_rate_limiter import RateLimiter


class FakeClock:
    def __init__(self, now=0.0):
        self.now = now

    def __call__(self):
        return self.now


@pytest.fixture
def clock():
    return FakeClock(100.0)


@pytest.fixture
def limiter(clock):
    return RateLimiter(limit=3, window=10, clock=clock)


def test_allows_calls_up_to_the_limit(limiter):
    assert [limiter.allow("ana") for _ in range(3)] == [True, True, True]


def test_blocks_the_call_over_the_limit(limiter):
    for _ in range(3):
        limiter.allow("ana")
    assert limiter.allow("ana") is False


def test_users_are_independent(limiter):
    for _ in range(4):
        limiter.allow("ana")
    assert limiter.allow("bob") is True


def test_window_slides_with_time(limiter, clock):
    limiter.allow("ana")          # t=100
    clock.now = 105
    limiter.allow("ana")          # t=105
    limiter.allow("ana")          # t=105
    assert limiter.allow("ana") is False
    clock.now = 110               # the t=100 call leaves the window
    assert limiter.allow("ana") is True
    assert limiter.allow("ana") is False


def test_rejected_calls_do_not_count(limiter, clock):
    for _ in range(3):
        limiter.allow("ana")      # t=100
    clock.now = 105
    for _ in range(5):
        assert limiter.allow("ana") is False
    clock.now = 110               # only the 3 accepted calls mattered
    assert limiter.allow("ana") is True


@pytest.mark.parametrize(
    "limit, window, message",
    [(0, 10, "limit"), (-1, 10, "limit"), (3, 0, "window"), (3, -5, "window")],
)
def test_invalid_constructor_arguments(limit, window, message):
    with pytest.raises(ValueError, match=message):
        RateLimiter(limit, window)


def test_empty_user_id_rejected(limiter):
    with pytest.raises(ValueError):
        limiter.allow("")
