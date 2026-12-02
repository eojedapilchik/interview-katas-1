# Revolut "Build It" — practice katas (Python)

Five timed katas modelled on the tasks candidates report from Revolut's live-coding round
(load balancer, ledger/transfers, URL shortener, reservations, inventory). Each kata is split
into the same three phases the interview uses: MVP → concurrency/constraints → DB design + Q&A.

## Layout

```
katas/          problem statements only (no solutions) — read ONE phase at a time
workspace/      where you code during a timed run (git-ignored except .gitkeep)
solutions/      reference solutions + tests — open only AFTER your run
notes/          Q&A cheat sheet (isolation levels, locking, scaling, SDLC)
```

## Setup (do this once, exactly like interview day)

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install pytest
pytest solutions -q          # should be all green
```

In PyCharm: Settings → Tools → Python Integrated Tools → Default test runner = **pytest**.
Learn these shortcuts until they're reflex: run test at caret, rerun last, rename, extract method.

## Protocol for a timed run (60 min)

| Time | What | Rule |
|---|---|---|
| 0–5 | Read phase 1, ask questions **out loud** | Write your assumptions as a comment at the top of the file |
| 5–20 | Phase 1 with TDD | Red → green → small refactor. Commit when green |
| 20–35 | Phase 2 (open the next section only now) | Add a multithreaded test that **fails** without the lock |
| 35–40 | Phase 3: talk through the DB design | Say it out loud; sketch the table + the critical SQL |
| 40–60 | Q&A drill from `notes/qa_cheatsheet.md` | Answer 3 random questions out loud, 2 min each |

Rules: no AI agents, autocomplete only. Narrate as you type. If you're stuck >2 min, simplify.

```bash
cp -r katas/01_load_balancer workspace/run1 && cd workspace/run1
# code load_balancer.py + test_load_balancer.py here
pytest -q
```

Goal: phase 1 of every kata in **under 10 minutes**, twice each, before the interview.

## Run log

| Date | Kata | Phase 1 time | Phase 2 done? | What slowed me down |
|---|---|---|---|---|
|  |  |  |  |  |
