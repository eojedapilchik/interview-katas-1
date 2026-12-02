import time

import pytest

import race_window as rw


@pytest.fixture
def widen_race_window(monkeypatch):
    """Make `race_window()` yield the CPU so unsynchronised code fails reliably."""
    monkeypatch.setattr(rw, "race_window", lambda: time.sleep(0))
