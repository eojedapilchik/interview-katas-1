"""Write these tests. Each currently fails with pytest.fail("TODO").

Suggested: create a FakeClock class and a `limiter` fixture (limit=3, window=10) first.
"""
import pytest

from ex01_rate_limiter import RateLimiter  # noqa: F401


def test_allows_calls_up_to_the_limit():
    pytest.fail("TODO: 3 calls allowed for the same user")


def test_blocks_the_call_over_the_limit():
    pytest.fail("TODO: 4th call within the window returns False")


def test_users_are_independent():
    pytest.fail("TODO: user B is not affected by user A hitting the limit")


def test_window_slides_with_time():
    pytest.fail("TODO: with a fake clock, after `window` seconds the oldest call expires")


def test_rejected_calls_do_not_count():
    pytest.fail("TODO: blocked calls must not extend the block")


def test_invalid_constructor_arguments():
    pytest.fail("TODO: parametrize (limit, window) bad pairs -> ValueError, use match=")


def test_empty_user_id_rejected():
    pytest.fail("TODO")
