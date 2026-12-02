# Revolut "Build It" — practice katas (Python)

Seven timed practice katas based on candidate reports and public preparation material:
load balancer, ledger/transfers, URL shortener, reservations, inventory, shopping cart,
and subscriptions. The phases are a practice structure, not a guaranteed interview format;
the actual task, timing and follow-ups can vary by role and interviewer.
Kata 3 also has an [option B](katas/03_url_shortener/OPTION_B_GAT.md), adapted from a
different company's Python interview exercise.

## Layout

```
katas/          problem statements only (no solutions) — read ONE phase at a time
workspace/      where you code during a timed run (git-ignored except .gitkeep)
solutions/      reference solutions + tests — open only AFTER your run
notes/          Q&A cheat sheet (isolation levels, locking, scaling, SDLC)
```

New to these topics or returning after a break? Start with the [progressive foundations track](practice/README.md) before the full katas.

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

For practice, try a run without AI agents and narrate as you type. Ask your recruiter
which tools are permitted in your actual interview; public accounts differ. If you're
stuck >2 min, simplify.

```bash
cp -r katas/01_load_balancer workspace/run1 && cd workspace/run1
# code load_balancer.py + test_load_balancer.py here
pytest -q
```

Goal: phase 1 of every kata in **under 10 minutes**, twice each, before the interview.

## Public research

These are individual reports or independently authored preparation projects, not an
official question bank. Requirements and interview rules may change.

- [Python practice repository](https://github.com/virtyaluk/revolut_coding): load
  balancer, ledger and URL shortener; includes SQL transfer examples. Its solutions
  may contain spoilers.
- [Python load balancer candidate report](https://www.reddit.com/r/interviews/comments/1po6hxo/revolut_interview_coding_session_rejected/):
  bounded registration, random selection and round robin.
- [Shopping cart candidate report](https://www.reddit.com/r/cscareerquestionsEU/comments/1vth7g5/build_it_coding_round_with_revolut_what_in_the/):
  quantity changes, concurrent access, database locking and indexes.
- [Subscription candidate report](https://www.reddit.com/r/cscareerquestionsEU/comments/1wya14x/failed_revoluts_build_it_livecoding_round/):
  one active subscription per user, monthly billing dates and concurrency.
- [Java preparation repository](https://github.com/tabmadi/revolut-interview-prep):
  additional rate limiter and TTL cache drills; these are practice ideas, not
  evidence that those exact tasks were asked.

## Run log

| Date | Kata | Phase 1 time | Phase 2 done? | What slowed me down |
|---|---|---|---|---|
|  |  |  |  |  |
