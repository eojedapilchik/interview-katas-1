# 2. Threads and shared state

## Mental model

A race occurs when the result depends on the interleaving of operations. `if available > 0` followed by decrement is a **check then act**: two callers can both observe one remaining room. Protect the whole invariant, not just the assignment, with `with lock:`. Every access that must see consistent shared state must use the same synchronization discipline.

The GIL in conventional CPython does not make compound business operations atomic; thread scheduling and I/O can interleave them. Other Python runtimes and free-threaded builds differ, so do not depend on incidental implementation-level atomicity. Threads are useful for overlapping I/O; CPU-bound parallelism depends on runtime and workload.

`Lock` protects a critical section; `RLock` allows re-entry by the same thread; `Event` signals; `Barrier` coordinates a fixed number of participants; `ThreadPoolExecutor` manages workers. One global lock is easy to reason about but limits parallelism. Per-account locks allow independent work, but acquire multiple locks in a consistent order to avoid deadlocks. Release locks even on exceptions with a context manager.

## Run and inspect

```bash
pytest practice/02_concurrency -v
```

[test_concurrency_examples.py](test_examples.py) forces a check-then-act interleaving using a barrier, then tests a separate locked implementation. The barrier in the unsafe example is deliberately between read and write; never put a barrier requiring multiple threads inside a lock that only one of them can hold. A start barrier alone increases contention but does not guarantee a race. Use timeouts to avoid a hanging exercise and inspect worker results so exceptions are visible.

## Drills

1. Implement a counter and a ten-seat reservation service. Launch 50 workers simultaneously; assert exactly 10 bookings succeed and capacity never goes below zero. Test concurrent reads and cancellation too. Put the start barrier before the service call, and use at least as many worker threads as barrier parties.
2. Explain which operations form the critical section. Make an unsafe version and devise a coordinated test that demonstrates the race, then fix it. Do not rely on `sleep` or on a lucky scheduler.
3. Implement two accounts and transfer with ordered locks. Test opposite-direction transfers, assert the total balance is conserved, and use bounded waits to expose hangs.
4. Explain: race vs deadlock, threads vs processes vs asyncio, and why the GIL does not protect your invariant.

**Ready to advance:** you can state an invariant, identify the shared state and protect the complete operation; your test checks outcomes and propagates worker errors.
