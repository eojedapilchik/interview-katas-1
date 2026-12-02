from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Lock


def test_controlled_check_then_act_race():
    seats = [1]
    both_read = Barrier(2, timeout=3)

    def unsafe_book():
        observed = seats[0]
        both_read.wait()
        if observed > 0:
            seats[0] = observed - 1
            return True
        return False

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: unsafe_book(), range(2)))
    assert sum(results) == 2  # two successes for one seat: invariant violated


def test_lock_protects_check_and_update():
    seats = [1]
    lock = Lock()
    start = Barrier(2, timeout=3)

    def book():
        start.wait()
        with lock:
            if seats[0] == 0:
                return False
            seats[0] -= 1
            return True

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: book(), range(2)))
    assert sum(results) == 1
    assert seats[0] == 0
