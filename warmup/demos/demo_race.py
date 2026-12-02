"""Lost updates and check-then-act races, then the fix.

Run: python warmup/demos/demo_race.py
"""
import threading
import time

N_THREADS = 10
N_INCREMENTS = 1_000


class UnsafeCounter:
    def __init__(self):
        self.value = 0

    def increment(self):
        current = self.value      # read
        time.sleep(0)             # widen the race window: "the scheduler switched here"
        self.value = current + 1  # write → may overwrite another thread's update


class SafeCounter:
    def __init__(self):
        self.value = 0
        self._lock = threading.Lock()

    def increment(self):
        with self._lock:
            current = self.value
            time.sleep(0)         # same window, but no other thread can enter
            self.value = current + 1


def hammer(counter):
    def work():
        for _ in range(N_INCREMENTS):
            counter.increment()

    threads = [threading.Thread(target=work) for _ in range(N_THREADS)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return counter.value


class UnsafeRegistry:
    """Check-then-act: capacity 10, but several threads pass the check together."""

    def __init__(self, capacity=10):
        self.capacity = capacity
        self.items = []

    def add(self, item):
        if len(self.items) < self.capacity:   # check
            time.sleep(0)
            self.items.append(item)           # act
            return True
        return False


def race_registry():
    reg = UnsafeRegistry()
    barrier = threading.Barrier(50)

    def work(i):
        barrier.wait()
        reg.add(i)

    threads = [threading.Thread(target=work, args=(i,)) for i in range(50)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return len(reg.items)


if __name__ == "__main__":
    expected = N_THREADS * N_INCREMENTS
    print(f"expected                 : {expected}")
    print(f"UnsafeCounter (no lock)  : {hammer(UnsafeCounter())}   <- lost updates")
    print(f"SafeCounter (with lock)  : {hammer(SafeCounter())}")
    print()
    print(f"UnsafeRegistry capacity 10, 50 threads -> {race_registry()} items   <- over capacity")
