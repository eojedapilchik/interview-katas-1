"""Exercise 04: per-account locks without deadlock.

Implement Bank.transfer so test_ex04_transfer.py passes.
Requirements: use each account's own lock (not one global lock), all-or-nothing, no overdraft,
and A->B concurrently with B->A must never deadlock. Call rw.race_window() between checking the
balance and changing it.
"""
from __future__ import annotations

import threading
from dataclasses import dataclass, field

import race_window as rw  # noqa: F401


class InsufficientFundsError(Exception):
    pass


@dataclass
class Account:
    id: str
    balance: int  # cents
    lock: threading.Lock = field(default_factory=threading.Lock, repr=False, compare=False)


class Bank:
    def __init__(self, accounts: list[Account]) -> None:
        self.accounts = {a.id: a for a in accounts}

    def total(self) -> int:
        return sum(a.balance for a in self.accounts.values())

    def transfer(self, src_id: str, dst_id: str, amount: int) -> None:
        raise NotImplementedError
