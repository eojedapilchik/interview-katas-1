"""Deadlock with opposite lock order, detected with a timeout, then fixed by ordering.

Run: python warmup/demos/demo_deadlock.py
"""
import threading
import time


class Account:
    def __init__(self, id, balance):
        self.id = id
        self.balance = balance
        self.lock = threading.Lock()


def transfer_naive(src, dst, amount, timeout):
    """Locks src then dst. A->B and B->A at the same time = circular wait."""
    if not src.lock.acquire(timeout=timeout):
        return False
    try:
        time.sleep(0.01)  # hold the first lock a moment so the other thread grabs its first lock
        if not dst.lock.acquire(timeout=timeout):  # real code would block forever here
            return False
        try:
            src.balance -= amount
            dst.balance += amount
            return True
        finally:
            dst.lock.release()
    finally:
        src.lock.release()


def transfer_ordered(src, dst, amount):
    first, second = sorted((src, dst), key=lambda a: a.id)  # same global order for everyone
    with first.lock, second.lock:
        time.sleep(0.01)
        src.balance -= amount
        dst.balance += amount
        return True


def run(fn, *extra):
    a, b = Account("A", 100), Account("B", 100)
    results = {}

    def t1():
        results["A->B"] = fn(a, b, 10, *extra)

    def t2():
        results["B->A"] = fn(b, a, 10, *extra)

    threads = [threading.Thread(target=t1), threading.Thread(target=t2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return results, a.balance + b.balance


if __name__ == "__main__":
    res, total = run(transfer_naive, 0.5)
    print(f"naive   : {res}  (False = would have deadlocked; timed out instead)  total={total}")
    res, total = run(transfer_ordered)
    print(f"ordered : {res}  total={total}")
