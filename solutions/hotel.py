"""Kata 4 reference solution — phases 1 + 2.

Assumptions:
- Identical rooms; we track how many are booked per night (not which room).
- A stay covers nights [check_in, check_out); check_out must be after check_in.
- One lock for the whole hotel: a booking touches several nights and must be all-or-nothing.
  (Per-night locks would need ordered acquisition — mention it as the scaling step.)
"""
from __future__ import annotations

import itertools
import threading
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta


class HotelError(Exception):
    pass


class NoAvailabilityError(HotelError):
    pass


class BookingNotFoundError(HotelError):
    pass


@dataclass(frozen=True)
class Booking:
    id: int
    guest: str
    check_in: date
    check_out: date

    def nights(self) -> list[date]:
        n = (self.check_out - self.check_in).days
        return [self.check_in + timedelta(days=i) for i in range(n)]


class Hotel:
    def __init__(self, rooms: int = 10, max_nights: int = 30) -> None:
        if rooms <= 0:
            raise ValueError("rooms must be positive")
        self._rooms = rooms
        self._max_nights = max_nights
        self._booked: dict[date, int] = defaultdict(int)
        self._bookings: dict[int, Booking] = {}
        self._ids = itertools.count(1)
        self._lock = threading.Lock()

    def book(self, guest: str, check_in: date, check_out: date) -> Booking:
        if not guest or not guest.strip():
            raise ValueError("guest is required")
        if check_out <= check_in:
            raise ValueError("check_out must be after check_in")
        if (check_out - check_in).days > self._max_nights:
            raise ValueError("stay too long")

        with self._lock:
            booking = Booking(next(self._ids), guest, check_in, check_out)
            nights = booking.nights()
            full = [n for n in nights if self._booked[n] >= self._rooms]
            if full:
                raise NoAvailabilityError(f"full on {full[0].isoformat()}")
            for n in nights:  # validated everything first -> all-or-nothing
                self._booked[n] += 1
            self._bookings[booking.id] = booking
            return booking

    def cancel(self, booking_id: int) -> None:
        with self._lock:
            booking = self._bookings.pop(booking_id, None)  # pop -> second cancel fails
            if booking is None:
                raise BookingNotFoundError(booking_id)
            for n in booking.nights():
                self._booked[n] -= 1

    def available(self, night: date) -> int:
        with self._lock:
            return self._rooms - self._booked.get(night, 0)
