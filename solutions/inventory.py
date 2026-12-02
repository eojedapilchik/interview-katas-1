"""Kata 5 reference solution — phases 1 + 2.

Assumptions:
- Integer quantities > 0; unknown SKU has 0 available.
- available = on_hand - reserved. Reservation is all-or-nothing per order.
- Releasing an unknown/already-released order is a no-op (idempotent), returns False.
"""
from __future__ import annotations

import threading
from collections import Counter
from typing import Mapping


class InventoryError(Exception):
    pass


class InsufficientStockError(InventoryError):
    pass


class DuplicateOrderError(InventoryError):
    pass


class Inventory:
    def __init__(self) -> None:
        self._on_hand: Counter[str] = Counter()
        self._reserved: Counter[str] = Counter()
        self._orders: dict[str, dict[str, int]] = {}
        self._lock = threading.Lock()

    # --- phase 1 -----------------------------------------------------------

    def add_stock(self, sku: str, qty: int) -> None:
        self._check_qty(qty)
        with self._lock:
            self._on_hand[sku] += qty

    def remove_stock(self, sku: str, qty: int) -> None:
        self._check_qty(qty)
        with self._lock:
            if self._available(sku) < qty:
                raise InsufficientStockError(sku)
            self._on_hand[sku] -= qty

    def available(self, sku: str) -> int:
        with self._lock:
            return self._available(sku)

    # --- phase 2 -----------------------------------------------------------

    def reserve(self, order_id: str, lines: Mapping[str, int]) -> None:
        if not lines:
            raise ValueError("order has no lines")
        for qty in lines.values():
            self._check_qty(qty)
        with self._lock:
            if order_id in self._orders:
                raise DuplicateOrderError(order_id)
            short = [sku for sku, qty in lines.items() if self._available(sku) < qty]
            if short:
                raise InsufficientStockError(", ".join(short))
            for sku, qty in lines.items():
                self._reserved[sku] += qty
            self._orders[order_id] = dict(lines)

    def release(self, order_id: str) -> bool:
        with self._lock:
            lines = self._orders.pop(order_id, None)
            if lines is None:
                return False
            for sku, qty in lines.items():
                self._reserved[sku] -= qty
            return True

    # --- helpers -----------------------------------------------------------

    def _available(self, sku: str) -> int:
        return self._on_hand[sku] - self._reserved[sku]

    @staticmethod
    def _check_qty(qty: int) -> None:
        if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
            raise ValueError("quantity must be a positive integer")
