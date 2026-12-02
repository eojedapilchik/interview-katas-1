"""Kata 2 reference solution — phases 1 + 2 (incl. idempotent transfers).

Assumptions:
- Single currency, amounts as Decimal with 2 decimal places; must be > 0.
- No overdraft.
- Per-account locks (not one global lock) so unrelated transfers run in parallel.
- Deadlock avoidance: always acquire account locks in a fixed order (by id).
"""
from __future__ import annotations

import threading
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

CENT = Decimal("0.01")


class BankError(Exception):
    pass


class AccountNotFoundError(BankError):
    pass


class AccountExistsError(BankError):
    pass


class InsufficientFundsError(BankError):
    pass


class InvalidAmountError(BankError):
    pass


@dataclass
class Account:
    id: str
    balance: Decimal = Decimal("0.00")
    lock: threading.Lock = field(default_factory=threading.Lock, repr=False, compare=False)


class Bank:
    def __init__(self) -> None:
        self._accounts: dict[str, Account] = {}
        self._registry_lock = threading.Lock()  # guards the dict, not balances
        self._processed: dict[str, None] = {}  # idempotency keys of applied transfers
        self._idempotency_lock = threading.Lock()

    # --- phase 1 -----------------------------------------------------------

    def open_account(self, account_id: str) -> None:
        with self._registry_lock:
            if account_id in self._accounts:
                raise AccountExistsError(account_id)
            self._accounts[account_id] = Account(account_id)

    def balance(self, account_id: str) -> Decimal:
        account = self._get(account_id)
        with account.lock:
            return account.balance

    def deposit(self, account_id: str, amount: Decimal | str) -> None:
        amount = self._parse(amount)
        account = self._get(account_id)
        with account.lock:
            account.balance += amount

    def withdraw(self, account_id: str, amount: Decimal | str) -> None:
        amount = self._parse(amount)
        account = self._get(account_id)
        with account.lock:
            self._debit(account, amount)

    # --- phase 2 -----------------------------------------------------------

    def transfer(
        self,
        source_id: str,
        target_id: str,
        amount: Decimal | str,
        idempotency_key: str | None = None,
    ) -> bool:
        """Returns True if applied, False if it was a replay of an applied key."""
        if source_id == target_id:
            raise BankError("cannot transfer to the same account")
        amount = self._parse(amount)
        source, target = self._get(source_id), self._get(target_id)

        first, second = sorted((source, target), key=lambda a: a.id)
        with first.lock, second.lock:
            if idempotency_key is not None:
                with self._idempotency_lock:
                    if idempotency_key in self._processed:
                        return False
            self._debit(source, amount)  # raises before any mutation if short
            target.balance += amount
            if idempotency_key is not None:
                with self._idempotency_lock:
                    self._processed[idempotency_key] = None
        return True

    # --- helpers -----------------------------------------------------------

    def _get(self, account_id: str) -> Account:
        with self._registry_lock:
            try:
                return self._accounts[account_id]
            except KeyError:
                raise AccountNotFoundError(account_id) from None

    @staticmethod
    def _debit(account: Account, amount: Decimal) -> None:
        if account.balance < amount:
            raise InsufficientFundsError(account.id)
        account.balance -= amount

    @staticmethod
    def _parse(amount: Decimal | str) -> Decimal:
        if isinstance(amount, float):
            raise InvalidAmountError("use Decimal or str, never float, for money")
        try:
            value = Decimal(amount)
        except (InvalidOperation, TypeError):
            raise InvalidAmountError(amount) from None
        if value <= 0 or value != value.quantize(CENT):
            raise InvalidAmountError(amount)
        return value
