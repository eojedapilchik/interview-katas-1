"""Test hook. Call `race_window()` between a READ of shared state and the WRITE that depends on it.

In production it does nothing. Tests replace it with `time.sleep(0)` to force a thread switch,
so a missing lock fails reliably instead of "passing by luck" under the GIL.
"""


def race_window() -> None:
    pass
