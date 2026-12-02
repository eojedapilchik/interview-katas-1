from __future__ import annotations

import threading
from dataclasses import dataclass, field

import race_window as rw


class InsufficientFundsError(Exception):
    pass


@dataclass
class Account:
    id: str
    balance: int
    lock: threading.Lock = field(default_factory=threading.Lock, repr=False, compare=False)


class Bank:
    def __init__(self, accounts: list[Account]) -> None:
        self.accounts = {a.id: a for a in accounts}

    def total(self) -> int:
        return sum(a.balance for a in self.accounts.values())

    def transfer(self, src_id: str, dst_id: str, amount: int) -> None:
        if src_id == dst_id:
            raise ValueError("same account")       # also avoids locking one Lock twice
        if amount <= 0:
            raise ValueError("amount must be positive")
        src, dst = self.accounts[src_id], self.accounts[dst_id]  # KeyError if unknown

        first, second = sorted((src, dst), key=lambda a: a.id)    # global lock order
        with first.lock, second.lock:
            if src.balance < amount:
                raise InsufficientFundsError(src_id)
            rw.race_window()
            src.balance -= amount
            dst.balance += amount
