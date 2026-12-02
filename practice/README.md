# Before the katas: progressive practice

This track is for rebuilding fluency before a full 40-minute exercise. Each lesson has a short explanation, small drills and a way to check your work. Work in order; repeat drills from memory until you can explain each decision aloud. These are suggested practice times, not interview requirements.

1. [Python, pytest and TDD](01_pytest/README.md) — 45–60 min
2. [Threads and shared state](02_concurrency/README.md) — 60–90 min
3. [Transactions and money](03_transactions/README.md) — 45–60 min
4. [Relational databases and locking](04_database/README.md) — 90–120 min
5. [Interview simulation and Q&A](05_interview/README.md) — repeat in 60-minute sessions

Run exercises from the repository root. Create your own files in `workspace/` so you can retry without looking at old answers. For a clean start:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install pytest
mkdir -p workspace/foundations
pytest practice -q
```

`pytest practice -q` runs the included executable examples explicitly. The repository's default `pytest` configuration only collects `solutions`; run your own files with `pytest workspace/foundations -q`. Examples are references, not a replacement for writing your own tests and implementation. When comfortable, move to [the katas](../README.md); start with the bank or hotel.

Keep a simple log: date, exercise, elapsed time, bugs found, and one thing to repeat. A concurrency test can demonstrate a violation but passing it cannot prove the absence of all races.
