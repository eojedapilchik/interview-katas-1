"""Semaphore, Event, Condition, Barrier, Queue, RLock: one small demo each.

Run: python warmup/demos/demo_primitives.py
"""
import queue
import threading
import time
from concurrent.futures import ThreadPoolExecutor


def demo_semaphore():
    """At most 3 workers inside at once (like a pool of 3 DB connections)."""
    sem = threading.BoundedSemaphore(3)
    inside = 0
    peak = 0
    lock = threading.Lock()

    def work(_):
        nonlocal inside, peak
        with sem:
            with lock:
                inside += 1
                peak = max(peak, inside)
            time.sleep(0.01)
            with lock:
                inside -= 1

    with ThreadPoolExecutor(max_workers=10) as pool:
        list(pool.map(work, range(20)))
    print(f"Semaphore(3): peak concurrent workers = {peak}")


def demo_event():
    """Workers block until a start signal."""
    go = threading.Event()
    started = []

    def worker(i):
        go.wait()
        started.append(i)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(5)]
    for t in threads:
        t.start()
    time.sleep(0.05)
    print(f"Event: before set -> started={len(started)}", end="; ")
    go.set()
    for t in threads:
        t.join()
    print(f"after set -> started={len(started)}")


def demo_condition():
    """Consumer waits until the producer has put an item."""
    cond = threading.Condition()
    items = []
    got = []

    def consumer():
        with cond:
            while not items:  # while, not if
                cond.wait()
            got.append(items.pop(0))

    def producer():
        time.sleep(0.05)
        with cond:
            items.append("order-1")
            cond.notify()

    c = threading.Thread(target=consumer)
    p = threading.Thread(target=producer)
    c.start(); p.start(); c.join(); p.join()
    print(f"Condition: consumer got {got}")


def demo_barrier():
    barrier = threading.Barrier(4)
    times = []

    def worker(i):
        time.sleep(0.01 * i)  # arrive at different times
        barrier.wait()        # ... but leave together
        times.append(time.perf_counter())

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(f"Barrier: release spread = {(max(times) - min(times)) * 1000:.2f} ms (≈ together)")


def demo_queue():
    """Producer/consumer with the standard library: no manual locking."""
    q: queue.Queue = queue.Queue(maxsize=2)
    out = []

    def consumer():
        while True:
            item = q.get()
            if item is None:  # sentinel = stop
                break
            out.append(item * 10)
            q.task_done()

    c = threading.Thread(target=consumer)
    c.start()
    for i in range(5):
        q.put(i)              # blocks when the queue is full (backpressure)
    q.put(None)
    c.join()
    print(f"Queue: processed {out}")


def demo_rlock():
    rlock = threading.RLock()

    def outer():
        with rlock:
            return inner()

    def inner():
        with rlock:  # same thread re-acquires: fine with RLock, deadlock with Lock
            return "ok"

    print(f"RLock: nested acquire -> {outer()}")
    plain = threading.Lock()
    plain.acquire()
    print(f"Lock : nested acquire with timeout -> {plain.acquire(timeout=0.1)} (would deadlock)")
    plain.release()


if __name__ == "__main__":
    demo_semaphore()
    demo_event()
    demo_condition()
    demo_barrier()
    demo_queue()
    demo_rlock()
