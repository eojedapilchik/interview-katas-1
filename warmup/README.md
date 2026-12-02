# Warm-up — before the katas

Goal: get pytest, threading and the Python bits the katas need back into your fingers.
Roughly **4–6 hours** total, split over 2–3 sessions. Do it in order.

| Step | What | Time |
|---|---|---|
| 1 | Read `01_pytest.md`, run its examples | 45 min |
| 2 | `exercises/ex01_pytest` — write the tests yourself | 30 min |
| 3 | Read `02_concurrency.md`, run every script in `demos/` | 1.5 h |
| 4 | `exercises/ex02`–`ex05` — implement until green | 1.5–2 h |
| 5 | Skim `03_python_toolkit.md` (dataclass, Decimal, collections…) | 30 min |
| 6 | `exercises/ex06` — puts it all together | 30 min |

Then start the katas (`../katas`).

## How to run

```bash
source .venv/bin/activate          # from repo root
pytest warmup/examples -v           # the pytest guide's examples (all green)
python warmup/demos/demo_race.py    # each demo prints what it proves
pytest warmup/exercises/test_ex02_counter.py -v   # red until you implement ex02
```

Each exercise is a `.py` file with stubs (`raise NotImplementedError`) plus a `test_*.py` that is
already written. Don't touch the test, make it pass. Compare with `warmup/solutions/` afterwards.

Exercise list:

| # | File | Concept |
|---|---|---|
| 01 | `ex01_pytest/` | You write the tests: fixtures, parametrize, raises, fake clock |
| 02 | `ex02_counter.py` | Race condition on `+=`, `Lock` |
| 03 | `ex03_pool.py` | Bounded resource with `Semaphore` (≈ "only 10 rooms") |
| 04 | `ex04_transfer.py` | Deadlock and lock ordering |
| 05 | `ex05_blocking_queue.py` | `Condition`: wait/notify, producer–consumer |
| 06 | `ex06_ticket_office.py` | Everything: dataclass, exceptions, idempotency, concurrency test |
