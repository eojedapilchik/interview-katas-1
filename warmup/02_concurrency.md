# 02 — Concurrency in Python (threading) refresher

Run the matching script in `demos/` after each section.

## 1. Mental model

- A **thread** shares memory with every other thread in the process. That's the whole problem:
  two threads can read and write the same object.
- A **race condition** = the result depends on the interleaving of threads.
- The **critical section** = the code that reads and writes shared state and must look
  *atomic* to other threads.

### The GIL: what it does and doesn't do

- CPython's Global Interpreter Lock lets only one thread execute Python bytecode at a time.
  The interpreter switches threads every ~5 ms (`sys.getswitchinterval()`) and on blocking I/O.
- **It does not make your code thread-safe.** A thread can be switched out *between* bytecodes.
  `count += 1` is several bytecodes: load, add, store. Check-then-act (`if x not in d: d[x] = v`)
  is several *statements*.
- Some single operations are atomic in CPython because they're one C call: `list.append`,
  `dict[k] = v`, `dict.pop(k, None)`, `deque.append/popleft`. Don't build correctness on this.
  Say it in the interview as "implementation detail, I'd still lock".
- Since Python 3.10 a tight `x += 1` loop rarely shows lost updates (the interpreter only switches
  at certain points). **"My test passed" ≠ "it's safe".** Free-threaded Python (3.13t/3.14t, no GIL)
  breaks such code immediately. That's why tests widen the race window (see §6).
- When threads help: **I/O-bound** work (network, DB, disk), because the GIL is released while
  waiting. CPU-bound → `multiprocessing` / `ProcessPoolExecutor`. Many concurrent I/O tasks on one
  thread → `asyncio`.

`demos/demo_race.py` shows a lost update, then the fix.

## 2. `threading.Lock`: mutual exclusion

```python
import threading

class Counter:
    def __init__(self):
        self._value = 0
        self._lock = threading.Lock()

    def increment(self):
        with self._lock:          # acquire ... release, even if an exception is raised
            self._value += 1

    @property
    def value(self):
        with self._lock:          # read under the lock too: consistent view
            return self._value
```

Rules:
- Always `with lock:`; never manual `acquire()`/`release()` without try/finally.
- **Same lock for every access** to that state, reads included.
- Keep the critical section short: no I/O, no sleeping, no calls into unknown code while holding it.
- Validate input *before* taking the lock (cheap, no shared state). Do check-then-act *inside* it.
- Never return a mutable internal object. Return a copy (`list(self._items)`).

### Check-then-act: THE pattern in every kata

```python
# WRONG: two threads can both pass the check
if len(self._rooms_booked) < self._capacity:
    self._rooms_booked.append(guest)

# RIGHT: check and act in one critical section
with self._lock:
    if len(self._rooms_booked) >= self._capacity:
        raise FullError()
    self._rooms_booked.append(guest)
```

## 3. `RLock`: re-entrant lock

A plain `Lock` held by thread T blocks T itself if it tries to acquire again → self-deadlock.
`RLock` can be re-acquired by the thread that owns it (it counts acquisitions).

```python
def transfer(self, ...):
    with self._lock:
        self.withdraw(...)   # withdraw() also does `with self._lock` → deadlock with Lock, OK with RLock
```

Prefer the cleaner fix: public methods take the lock, private `_withdraw_unlocked()` helpers
assume it's held. Mention RLock as an alternative.

## 4. Other primitives (`demos/demo_primitives.py`)

| Primitive | Use it for | Kata link |
|---|---|---|
| `Semaphore(n)` / `BoundedSemaphore(n)` | At most *n* threads inside at once | connection pool, "max 10 concurrent" |
| `Event` | One-shot signal: "ready", "stop" | start all workers together, graceful shutdown |
| `Condition` | Wait until a *predicate* on shared state is true | blocking queue, "wait until a room frees up" |
| `Barrier(n)` | n threads wait for each other, then all go | **tests**: maximise contention |
| `queue.Queue` | Thread-safe FIFO with blocking `get`/`put` and `maxsize` | producer/consumer; usually beats hand-made Condition code |

### Condition in detail (the one people forget)

```python
cond = threading.Condition()       # has its own lock inside

# consumer
with cond:
    while not items:               # ALWAYS a while loop, never `if` (spurious wakeups / stolen item)
        cond.wait()                # releases the lock while sleeping, re-acquires on wake
    item = items.pop(0)

# producer
with cond:
    items.append(x)
    cond.notify()                  # wake one waiter (notify_all() to wake every waiter)
```

`cond.wait_for(lambda: items, timeout=1.0)` wraps the while loop for you.

## 5. Deadlock (`demos/demo_deadlock.py`)

Thread 1: holds A, wants B. Thread 2: holds B, wants A. Both wait forever.

Four conditions, all needed: mutual exclusion, hold-and-wait, no preemption, **circular wait**.
Break one, usually circular wait:

```python
def transfer(self, src, dst, amount):
    first, second = sorted((src, dst), key=lambda a: a.id)   # global order
    with first.lock, second.lock:
        ...
```

Other mitigations: `lock.acquire(timeout=...)` and back off, or one coarse lock (no deadlock,
less parallelism). In the interview, say the trade-off out loud: *"one lock for the whole bank is
simplest and correct; per-account locks scale but need ordering to avoid deadlock."*

## 6. Testing concurrent code

Concurrency bugs are non-deterministic, so you design the test to make the race likely and the
assertion strict.

```python
import threading
from concurrent.futures import ThreadPoolExecutor

def test_never_overbooks():
    hotel = Hotel(rooms=10)
    n = 50
    barrier = threading.Barrier(n)            # all threads start together → max contention

    def attempt(i):
        barrier.wait()
        try:
            hotel.book(f"guest{i}")
            return True
        except FullError:
            return False

    with ThreadPoolExecutor(max_workers=n) as pool:   # max_workers >= n or Barrier deadlocks!
        results = list(pool.map(attempt, range(n), timeout=5))

    assert sum(results) == 10                 # exact invariant, not "<= 10"
```

Checklist:
- Assert an **invariant**: total money conserved, count == capacity, no duplicates.
- Use a `timeout` (`pool.map(..., timeout=5)` / `future.result(timeout=5)`) so a deadlock fails
  the test instead of hanging the session.
- Exceptions raised in a worker surface when you read `.result()` / iterate `map`. Read them,
  or they're silently lost.
- Prove the test is meaningful: remove the lock once and see it fail. If it doesn't fail, widen
  the window. In practice tests only (or a debug hook), put `time.sleep(0)` between the check and
  the act to force a thread switch.
- Repeat-run flaky suspects: `for _ in range(20): ...` inside the test, or `pytest --count` with
  the `pytest-repeat` plugin.

## 7. `concurrent.futures` quick reference

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

with ThreadPoolExecutor(max_workers=8) as pool:
    futures = [pool.submit(work, x) for x in items]
    for f in as_completed(futures):
        print(f.result())                    # re-raises the worker's exception

    results = list(pool.map(work, items))    # ordered results, lazy → wrap in list()
```

The `with` block waits for all tasks on exit (`shutdown(wait=True)`).

## 8. Answers to have ready

- **Thread vs process vs asyncio?** Threads: shared memory, I/O-bound, GIL limits CPU parallelism.
  Processes: true parallelism, no shared memory (pickling cost). asyncio: one thread, cooperative,
  great for many I/O waits, one blocking call stalls everything.
- **Is a dict thread-safe?** Single ops are atomic in CPython, compound ops are not. Lock them.
- **How do you know your code is thread-safe?** Shared mutable state identified; every access
  guarded by the same lock; no check-then-act outside it; invariants tested under contention.
- **Lock vs atomic DB update?** In memory → lock. With a DB → push the invariant into the DB:
  a conditional `UPDATE ... WHERE stock >= :qty`, constraints, or `SELECT ... FOR UPDATE`. A Python
  lock only protects one process; with several app instances it guarantees nothing.
  **This last point is the bridge to phase 3, so say it.**
