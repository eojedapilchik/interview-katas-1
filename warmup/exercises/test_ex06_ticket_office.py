import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

from ex06_ticket_office import (
    AlreadyHasTicketError,
    SoldOutError,
    Ticket,
    TicketNotFoundError,
    TicketOffice,
)


@pytest.fixture
def office():
    return TicketOffice(seats=2)


def test_reserve(office):
    t = office.reserve("ana", "req-1")
    assert isinstance(t, Ticket) and t.user == "ana"
    assert office.available == 1


def test_sold_out(office):
    office.reserve("ana", "r1")
    office.reserve("bob", "r2")
    with pytest.raises(SoldOutError):
        office.reserve("cid", "r3")


def test_one_ticket_per_user(office):
    office.reserve("ana", "r1")
    with pytest.raises(AlreadyHasTicketError):
        office.reserve("ana", "r2")


def test_same_request_id_is_idempotent(office):
    first = office.reserve("ana", "r1")
    assert office.reserve("ana", "r1") == first
    assert office.available == 1


def test_retry_after_sold_out_still_returns_original_ticket(office):
    t = office.reserve("ana", "r1")
    office.reserve("bob", "r2")
    assert office.reserve("ana", "r1") == t


def test_cancel_frees_seat_once(office):
    t = office.reserve("ana", "r1")
    office.cancel(t.id)
    assert office.available == 2
    with pytest.raises(TicketNotFoundError):
        office.cancel(t.id)
    office.reserve("ana", "r9")  # can buy again after cancelling


@pytest.mark.parametrize("bad", [("", "r1"), ("ana", "")])
def test_validation(office, bad):
    with pytest.raises(ValueError):
        office.reserve(*bad)


def test_concurrent_rush_sells_exactly_capacity(widen_race_window):
    office = TicketOffice(seats=10)
    barrier = threading.Barrier(60)

    def attempt(i):
        barrier.wait()
        try:
            office.reserve(f"user{i}", f"req{i}")
            return True
        except SoldOutError:
            return False

    with ThreadPoolExecutor(max_workers=60) as pool:
        assert sum(pool.map(attempt, range(60), timeout=10)) == 10
    assert office.available == 0


def test_concurrent_retries_of_same_request_create_one_ticket(widen_race_window):
    office = TicketOffice(seats=10)
    barrier = threading.Barrier(20)

    def attempt(_):
        barrier.wait()
        return office.reserve("ana", "req-1")

    with ThreadPoolExecutor(max_workers=20) as pool:
        tickets = set(pool.map(attempt, range(20), timeout=10))
    assert len(tickets) == 1
    assert office.available == 9
