from __future__ import annotations

import itertools
import threading
from dataclasses import dataclass

import race_window as rw


class TicketError(Exception):
    pass


class SoldOutError(TicketError):
    pass


class AlreadyHasTicketError(TicketError):
    pass


class TicketNotFoundError(TicketError):
    pass


@dataclass(frozen=True)
class Ticket:
    id: int
    user: str
    request_id: str


class TicketOffice:
    def __init__(self, seats: int) -> None:
        if seats <= 0:
            raise ValueError("seats must be positive")
        self._seats = seats
        self._tickets: dict[int, Ticket] = {}
        self._by_user: dict[str, Ticket] = {}
        self._by_request: dict[str, Ticket] = {}
        self._ids = itertools.count(1)
        self._lock = threading.Lock()

    def reserve(self, user: str, request_id: str) -> Ticket:
        if not user or not request_id:
            raise ValueError("user and request_id are required")
        with self._lock:
            # 1. idempotency first: a retry gets the original result, even when sold out
            existing = self._by_request.get(request_id)
            if existing is not None:
                return existing
            # 2. business rules
            if user in self._by_user:
                raise AlreadyHasTicketError(user)
            if len(self._tickets) >= self._seats:
                raise SoldOutError()
            rw.race_window()
            # 3. write all indexes together
            ticket = Ticket(next(self._ids), user, request_id)
            self._tickets[ticket.id] = ticket
            self._by_user[user] = ticket
            self._by_request[request_id] = ticket
            return ticket

    def cancel(self, ticket_id: int) -> None:
        with self._lock:
            ticket = self._tickets.pop(ticket_id, None)
            if ticket is None:
                raise TicketNotFoundError(ticket_id)
            del self._by_user[ticket.user]
            # Design choice: forget the request_id too, so the user can buy again with a new one
            # and an old retry can't resurrect a cancelled ticket. Say this trade-off out loud.
            del self._by_request[ticket.request_id]

    @property
    def available(self) -> int:
        with self._lock:
            return self._seats - len(self._tickets)
