# 5. Interview simulation

Your recruiter notes say 40 minutes coding plus 20 minutes Q&A, PyCharm, core Python and pytest, AI autocomplete allowed but no code agents. Confirm the current instructions with the recruiter. Treat the stages below as a rehearsal; follow the interviewer if their pacing differs.

## Run the simulation

- **Before the timer:** open the project, interpreter and test runner; verify a trivial test runs. Prepare a blank file. No framework scaffolding.
- **0–5 min:** clarify requirements and constraints out loud. Lead: inputs, outputs, errors, empty/invalid input, capacity, concurrency, storage, and money/dates as relevant. Ask the highest-impact questions first; if an answer is unavailable, state an assumption and proceed.
- **5–20 min:** implement a small MVP with TDD. Run each new test, describe decisions, and keep a working solution.
- **20–35 min:** add the next constraint and concurrency. State the invariant; implement the smallest correct synchronization; test contention and error cases.
- **35–40 min:** run the complete tests, inspect failures and review the public behavior and code. Explain remaining trade-offs. Use these minutes flexibly if the actual stage takes longer.
- **40–60 min:** sketch the relational design and critical transaction, then answer several questions aloud. Practice explaining how you would improve and operate the service.

## Question deck

Answer in about two minutes, then compare with [the cheat sheet](../../notes/qa_cheatsheet.md) and [database lesson](../04_database/README.md).

1. What is a race, and why is a thread-safe dictionary alone not enough for check-then-act?
2. What is the critical section in your solution? How would you reduce lock contention without introducing deadlocks?
3. Explain ACID and each isolation level; give a concrete anomaly and a remedy.
4. Contrast optimistic and pessimistic locking, including conflicts, retries, and concurrent inserts.
5. Show a transfer transaction. How do you enforce invariants, avoid deadlocks, and handle retries and duplicate requests?
6. How would you find a slow database query? What is the cost of an index?
7. Contrast partitioning, regional sharding, replicas and CQRS, including operational costs and consistency.
8. Describe the software development lifecycle: requirements, design, tests, review, CI, deployment, monitoring and iteration. How would you roll back a risky change?
9. How would you evolve from an in-memory implementation to a relational database? What integration tests would you add?

## Self-review

Record total time, requirements clarified, tests written, final test result, concurrency invariant and SQL trade-off. Identify your slowest step and repeat that small drill before the next full run. Once comfortable, run [bank](../../katas/02_bank_ledger/README.md) and [hotel](../../katas/04_hotel_reservations/README.md) under the timer. The later system-design interview deserves a separate preparation track; this one focuses on Build It.
