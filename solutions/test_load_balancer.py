import random
import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

from load_balancer import (
    CapacityExceededError,
    DuplicateInstanceError,
    LoadBalancer,
    NoInstancesError,
    RandomStrategy,
    RoundRobinStrategy,
    UnknownInstanceError,
)


def addr(i: int) -> str:
    return f"10.0.0.{i}:8080"


# --- phase 1 ---------------------------------------------------------------

def test_registers_instance():
    lb = LoadBalancer()
    lb.register(addr(1))
    assert lb.instances() == [addr(1)]


def test_rejects_duplicate():
    lb = LoadBalancer()
    lb.register(addr(1))
    with pytest.raises(DuplicateInstanceError):
        lb.register(addr(1))


def test_rejects_eleventh_instance():
    lb = LoadBalancer()
    for i in range(10):
        lb.register(addr(i))
    with pytest.raises(CapacityExceededError):
        lb.register(addr(10))


@pytest.mark.parametrize("bad", ["", "   ", None])
def test_rejects_invalid_address(bad):
    with pytest.raises(ValueError):
        LoadBalancer().register(bad)


def test_get_without_instances_fails():
    with pytest.raises(NoInstancesError):
        LoadBalancer().get()


def test_random_get_returns_registered_instance():
    lb = LoadBalancer(RandomStrategy(random.Random(42)))
    for i in range(3):
        lb.register(addr(i))
    picks = {lb.get() for _ in range(100)}
    assert picks == {addr(0), addr(1), addr(2)}


# --- phase 2 ---------------------------------------------------------------

def test_round_robin_cycles_in_order():
    lb = LoadBalancer(RoundRobinStrategy())
    for i in range(3):
        lb.register(addr(i))
    assert [lb.get() for _ in range(4)] == [addr(0), addr(1), addr(2), addr(0)]


def test_unregister():
    lb = LoadBalancer()
    lb.register(addr(1))
    lb.unregister(addr(1))
    with pytest.raises(NoInstancesError):
        lb.get()
    with pytest.raises(UnknownInstanceError):
        lb.unregister(addr(1))


def test_concurrent_registration_never_exceeds_capacity():
    lb = LoadBalancer()
    barrier = threading.Barrier(50)

    def attempt(i):
        barrier.wait()  # maximise contention: everyone starts together
        try:
            lb.register(addr(i))
            return True
        except CapacityExceededError:
            return False

    with ThreadPoolExecutor(max_workers=50) as pool:
        results = list(pool.map(attempt, range(50)))

    assert sum(results) == 10
    assert len(lb.instances()) == 10


def test_concurrent_duplicate_registration_succeeds_once():
    lb = LoadBalancer()
    barrier = threading.Barrier(20)

    def attempt(_):
        barrier.wait()
        try:
            lb.register(addr(1))
            return True
        except DuplicateInstanceError:
            return False

    with ThreadPoolExecutor(max_workers=20) as pool:
        assert sum(pool.map(attempt, range(20))) == 1


def test_concurrent_round_robin_is_evenly_distributed():
    lb = LoadBalancer(RoundRobinStrategy())
    for i in range(4):
        lb.register(addr(i))
    with ThreadPoolExecutor(max_workers=16) as pool:
        picks = list(pool.map(lambda _: lb.get(), range(400)))
    assert all(picks.count(addr(i)) == 100 for i in range(4))
