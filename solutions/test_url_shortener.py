import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

from url_shortener import (
    AliasTakenError,
    InvalidUrlError,
    NotFoundError,
    UrlShortener,
    encode_base62,
)


class FakeClock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


URL = "https://revolut.com/a/very/long/path"


# --- phase 1 ---------------------------------------------------------------

def test_shorten_and_resolve():
    s = UrlShortener()
    code = s.shorten(URL)
    assert len(code) >= 6
    assert s.resolve(code) == URL


def test_same_url_same_code():
    s = UrlShortener()
    assert s.shorten(URL) == s.shorten(URL)


def test_different_urls_different_codes():
    s = UrlShortener()
    assert s.shorten(URL) != s.shorten(URL + "2")


@pytest.mark.parametrize("bad", ["", "revolut.com", "ftp://x.com", "https://", None])
def test_rejects_invalid_url(bad):
    with pytest.raises(InvalidUrlError):
        UrlShortener().shorten(bad)


def test_unknown_code():
    with pytest.raises(NotFoundError):
        UrlShortener().resolve("nope")


@pytest.mark.parametrize("n,expected", [(0, "0"), (61, "Z"), (62, "10")])
def test_base62(n, expected):
    assert encode_base62(n) == expected


# --- phase 2 ---------------------------------------------------------------

def test_custom_alias():
    s = UrlShortener()
    assert s.shorten(URL, alias="promo") == "promo"
    assert s.resolve("promo") == URL
    with pytest.raises(AliasTakenError):
        s.shorten("https://other.com", alias="promo")


def test_link_expires():
    clock = FakeClock()
    s = UrlShortener(clock=clock)
    code = s.shorten(URL, ttl=60)
    clock.now += 59
    assert s.resolve(code) == URL
    clock.now += 1
    with pytest.raises(NotFoundError):
        s.resolve(code)


def test_expired_url_gets_a_fresh_code():
    clock = FakeClock()
    s = UrlShortener(clock=clock)
    old = s.shorten(URL, ttl=10)
    clock.now += 10
    new = s.shorten(URL)
    assert new != old and s.resolve(new) == URL


def test_concurrent_distinct_urls_get_unique_codes():
    s = UrlShortener()
    with ThreadPoolExecutor(max_workers=32) as pool:
        codes = list(pool.map(lambda i: s.shorten(f"https://x.com/{i}"), range(2000)))
    assert len(set(codes)) == 2000


def test_concurrent_same_url_gets_one_code():
    s = UrlShortener()
    barrier = threading.Barrier(20)

    def go(_):
        barrier.wait()
        return s.shorten(URL)

    with ThreadPoolExecutor(max_workers=20) as pool:
        assert len(set(pool.map(go, range(20)))) == 1
