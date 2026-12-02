# Context for Claude Code

This repo is Alcides's prep for Revolut's **"Build It"** interview (Backend Engineer, Python),
followed later by a "Design It" system-design round. Senior backend engineer (~7 yrs), rusty on
pytest and threading, so the warm-up comes before the katas. Prefers direct, pragmatic, structured help.

## The interview (from the recruiter prep call + Revolut's hiring guide)
- 60 min: ~40 min live coding in PyCharm + ~20 min technical Q&A. Speed is the main reason people fail.
- Core Python only, no frameworks; pytest allowed. AI autocomplete allowed, no coding agents.
- First ~5 min: ask clarifying questions, lead like a lead engineer, don't assume.
- Stages of ~15 min, each unlocked by finishing the previous one:
  1. MVP function with tests (TDD valued; everything must be tested)
  2. Constraint + concurrency, e.g. "only 10 rooms": locks, thread safety
  3. "How would you design it with a relational DB?" + how to improve the code
- Q&A topics: concurrency, isolation levels (all, pros/cons), optimistic vs pessimistic locking,
  DB optimisation (regional sharding, partitioning, monitoring, CQRS, finding bottlenecks), SDLC.
- Tasks candidates report: load balancer (max 10, no duplicates, random/round-robin), account
  transfers/ledger, URL shortener, inventory/warehouse, reservations (hotel/restaurant).
- Revolut stack: Python 3.11, FastAPI, Django, Celery, Airflow, Redis, PostgreSQL 13/14, GCP.

## Repo layout
- `warmup/`: do this FIRST. Guides `01_pytest.md`, `02_concurrency.md`, `03_python_toolkit.md`;
  runnable `demos/`; `exercises/` (stubs + pre-written tests; the user implements them);
  `solutions/` (reference). `exercises/race_window.py` + the `widen_race_window` fixture force
  thread switches so missing locks fail reliably.
- `katas/`: 5 timed problem statements, 3 phases each, separated by STOP markers.
- `solutions/`: kata reference solutions + tests (`pytest` runs these + `warmup/examples`).
- `notes/qa_cheatsheet.md`: Q&A prep.

## How to help in this repo
- When the user works an exercise or kata, act as a coach/interviewer: don't write the solution for
  them unless asked; review their code, point out races, missing tests, naming, edge cases.
- Keep solutions simple (one lock, no premature patterns): interviewers penalise overengineering.
- Don't edit files under `warmup/exercises/test_*.py` or kata statements unless asked.
- Run tests with `pytest <path> -q`; exercise tests are red until implemented, by design.
