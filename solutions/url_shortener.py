"""Kata 3 reference solution — phases 1 + 2.

Assumptions:
- Codes are base62 of an incrementing counter (short, collision-free; not unguessable).
- Valid URL = http/https scheme + non-empty host.
- Same URL -> same auto code (custom aliases are separate entries).
- Time is injected (`clock`) so expiry is testable.
"""
from __future__ import annotations

import re
import threading
import time
from dataclasses import dataclass
from typing import Callable
from urllib.parse import urlparse

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALIAS_RE = re.compile(r"^[A-Za-z0-9_-]{3,32}$")


class ShortenerError(Exception):
    pass


class InvalidUrlError(ShortenerError):
    pass


class AliasTakenError(ShortenerError):
    pass


class NotFoundError(ShortenerError):
    pass


def encode_base62(n: int) -> str:
    if n == 0:
        return ALPHABET[0]
    out = []
    while n:
        n, rem = divmod(n, 62)
        out.append(ALPHABET[rem])
    return "".join(reversed(out))


@dataclass(frozen=True)
class Link:
    url: str
    expires_at: float | None = None


class UrlShortener:
    def __init__(self, clock: Callable[[], float] = time.monotonic, min_length: int = 6) -> None:
        self._clock = clock
        self._offset = 62 ** (min_length - 1)  # makes every auto code >= min_length chars
        self._counter = 0
        self._links: dict[str, Link] = {}
        self._code_by_url: dict[str, str] = {}
        self._lock = threading.Lock()

    def shorten(self, url: str, alias: str | None = None, ttl: float | None = None) -> str:
        self._validate_url(url)
        if ttl is not None and ttl <= 0:
            raise ValueError("ttl must be positive")
        expires_at = self._clock() + ttl if ttl is not None else None

        with self._lock:
            if alias is not None:
                if not ALIAS_RE.match(alias):
                    raise ValueError("invalid alias")
                if alias in self._links:
                    raise AliasTakenError(alias)
                self._links[alias] = Link(url, expires_at)
                return alias

            existing = self._code_by_url.get(url)
            if existing and not self._expired(self._links[existing]):
                return existing

            code = self._next_code()
            self._links[code] = Link(url, expires_at)
            self._code_by_url[url] = code
            return code

    def resolve(self, code: str) -> str:
        with self._lock:
            link = self._links.get(code)
            if link is None or self._expired(link):
                raise NotFoundError(code)
            return link.url

    def _next_code(self) -> str:
        while True:  # skip codes already taken by a custom alias
            code = encode_base62(self._offset + self._counter)
            self._counter += 1
            if code not in self._links:
                return code

    def _expired(self, link: Link) -> bool:
        return link.expires_at is not None and self._clock() >= link.expires_at

    @staticmethod
    def _validate_url(url: str) -> None:
        if not isinstance(url, str):
            raise InvalidUrlError(url)
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise InvalidUrlError(url)
