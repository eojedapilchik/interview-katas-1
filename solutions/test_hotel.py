import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import pytest

from hotel import BookingNotFoundError, Hotel, NoAvailabilityError

D1, D2, D3, D4 = (date(2026, 12, d) for d in (24, 25, 26, 27))


# --- phase 1 ---------------------------------------------------------------

def test_booking_reduces_availability_for_each_night():
    h = Hotel(rooms=2)
    h.book("ana", D1, D3)
    assert (h.available(D1), h.available(D2), h.available(D3)) == (1, 1, 2)


def test_checkout_night_is_free():
    h = Hotel(rooms=1)
    h.book("ana", D1, D2)
    h.book("bob", D2, D3)  # back-to-back is fine


def test_rejects_when_any_night_is_full_and_books_nothing():
    h = Hotel(rooms=1)
    h.book("ana", D2, D3)
    with pytest.raises(NoAvailabilityError):
        h.book("bob", D1, D4)
    assert h.available(D1) == 1 and h.available(D3) == 1


@pytest.mark.parametrize("ci,co", [(D2, D2), (D3, D1)])
def test_rejects_invalid_dates(ci, co):
    with pytest.raises(ValueError):
        Hotel().book("ana", ci, co)


def test_cancel_frees_rooms_once():
    h = Hotel(rooms=1)
    b = h.book("ana", D1, D3)
    h.cancel(b.id)
    assert h.available(D1) == 1
    with pytest.raises(BookingNotFoundError):
        h.cancel(b.id)
    assert h.available(D1) == 1


# --- phase 2 ---------------------------------------------------------------

def test_concurrent_bookings_never_overbook():
    h = Hotel(rooms=10)
    barrier = threading.Barrier(50)

    def attempt(i):
        barrier.wait()
        try:
            h.book(f"guest{i}", D1, D3)
            return True
        except NoAvailabilityError:
            return False

    with ThreadPoolExecutor(max_workers=50) as pool:
        assert sum(pool.map(attempt, range(50))) == 10
    assert h.available(D1) == 0 and h.available(D2) == 0


def test_concurrent_double_cancel_frees_one_room():
    h = Hotel(rooms=1)
    b = h.book("ana", D1, D2)
    barrier = threading.Barrier(10)

    def attempt(_):
        barrier.wait()
        try:
            h.cancel(b.id)
            return True
        except BookingNotFoundError:
            return False

    with ThreadPoolExecutor(max_workers=10) as pool:
        assert sum(pool.map(attempt, range(10))) == 1
    assert h.available(D1) == 1
