# Q&A cheat sheet — Build It technical conversation

Drill: pick 3 headings at random, answer each **out loud in 2 minutes**, then check here.

## 1. Python concurrency

- **GIL**: only one thread runs Python bytecode at a time. It does *not* make your code
  thread-safe: `x += 1`, `if k not in d: d[k] = v` are several bytecodes → race conditions.
  Do not rely on implementation-specific atomicity of individual collection operations; compound
  check-then-act requires synchronization. Free-threaded builds and other runtimes differ.
- Threads = good for I/O-bound work. CPU-bound → `multiprocessing` / `ProcessPoolExecutor`
  (or native extensions that release the GIL). asyncio = single thread, cooperative, I/O-bound.
- Primitives: `Lock`, `RLock` (re-entrant), `Condition`, `Semaphore` (limit N concurrent),
  `Event`, `Barrier` (great in tests), `queue.Queue` (thread-safe producer/consumer).
- **Deadlock**: four conditions (mutual exclusion, hold-and-wait, no preemption, circular wait).
  Fix: global lock ordering (e.g. by account id), timeouts (`lock.acquire(timeout=…)`), fewer locks.
- **Race test pattern**: `Barrier(n)` + `ThreadPoolExecutor` → assert invariant (no overbooking,
  money conserved). Run it without the lock first to show it fails.
- Lock granularity: one global lock = simple, correct, a bottleneck. Per-entity locks = parallel,
  needs ordering. Say this trade-off explicitly.

## 2. ACID

- **Atomicity**: all or nothing (transaction rollback).
- **Consistency**: constraints/invariants hold before and after (CHECK balance >= 0, FK, UNIQUE).
- **Isolation**: concurrent transactions don't see each other's partial work — to a degree set
  by the isolation level.
- **Durability**: committed = survives a crash (WAL, fsync).

## 3. Isolation levels (SQL standard + what PostgreSQL actually does)

| Level | Dirty read | Non-repeatable read | Phantom | Postgres notes |
|---|---|---|---|---|
| Read Uncommitted | possible | possible | possible | PG treats it as Read Committed |
| **Read Committed** (PG default) | no | possible | possible | each *statement* sees a fresh snapshot |
| Repeatable Read | no | no | possible (std) | PG = snapshot isolation: no phantoms either, but **write skew** possible; conflicting updates fail with serialization error |
| Serializable | no | no | no | PG uses SSI: optimistic, aborts with `40001` → **you must retry** |

Anomalies to define in one sentence each:
- **Dirty read**: read another tx's uncommitted data.
- **Non-repeatable read**: same row read twice gives different values.
- **Phantom**: same query returns a different *set* of rows.
- **Lost update**: two read-modify-write cycles, one overwrites the other.
  (Read Committed + `SELECT balance` then `UPDATE balance = <computed>` → lost update.)
- **Write skew**: two txs read an overlapping set, write disjoint rows, together break an
  invariant (classic: two doctors both go off call).

Pros/cons: higher level = fewer anomalies, more aborts/retries or blocking, lower throughput.
Typical answer: Read Committed + explicit row locks or atomic conditional updates for the hot
path; Serializable for complex invariants where retry cost is acceptable.

## 4. Optimistic vs pessimistic locking

**Pessimistic** — lock first, then work.
```sql
BEGIN;
SELECT balance FROM accounts WHERE id IN (:a, :b) ORDER BY id FOR UPDATE;  -- ordered → no deadlock
UPDATE accounts SET balance = balance - :amt WHERE id = :a;
UPDATE accounts SET balance = balance + :amt WHERE id = :b;
COMMIT;
```
+ simple, no retries; − blocking, deadlock risk, bad for long transactions.
Use when contention is **high** and conflicts are likely (hot accounts, hot dates).
Variants: `FOR UPDATE NOWAIT`, `FOR UPDATE SKIP LOCKED` (work queues).

**Optimistic** — work, then check nobody changed it.
```sql
UPDATE accounts SET balance = :new, version = version + 1
WHERE id = :id AND version = :read_version;   -- 0 rows → conflict → retry
```
+ no lock held during application work before the update; the UPDATE still locks the row. − retries under contention, wasted work.
Use when conflicts are **rare** (user profile edits, low-traffic entities).

**Best of both for counters/stock** — atomic conditional update, no read first:
```sql
UPDATE room_nights SET booked = booked + 1
WHERE hotel_id = :h AND night = :n AND booked < capacity;   -- 0 rows → full
```
Plus DB constraints as the last line of defence: `CHECK (balance >= 0)`, `UNIQUE (alias)`.

## 5. Idempotency (money!)

- Client sends an `Idempotency-Key`; store it with a UNIQUE constraint in the **same transaction**
  as the effect. Replay → return the stored result. Protects against retries/timeouts.
- Related: exactly-once is really at-least-once delivery + idempotent consumer.

## 6. Database optimisation

- **Find the bottleneck first**: `EXPLAIN (ANALYZE, BUFFERS)`, `pg_stat_statements` (top queries
  by total time), slow query log, lock waits (`pg_locks`, `pg_stat_activity`), p95/p99 latency,
  connection pool saturation, CPU/IO, replication lag.
- **Indexes**: B-tree default; composite index column order = equality first, then range;
  covering indexes (`INCLUDE`); partial indexes (`WHERE status = 'PENDING'`). Cost: slower writes.
- **Connection pooling**: PgBouncer; too many connections kill Postgres.
- **Read replicas**: scale reads; beware replication lag (read-your-writes).
- **Caching**: Redis cache-aside; invalidation + TTL; never cache balances as source of truth.
- **Partitioning** (one DB, one table split): by range (date) or list/hash. Pruning speeds queries,
  dropping old partitions is cheap. Good for time-series like transactions.
- **Sharding** (many DBs): by key (user_id hash) or **regional** (data residency — EU data in EU,
  lower latency). Cost: cross-shard queries/transactions are hard (sagas), resharding is painful,
  hot shards.
- **CQRS**: separate write model (normalised, transactional) from read models (denormalised,
  maybe other stores), synced by events. + each side scales/optimises independently;
  − eventual consistency, more moving parts. Often paired with event sourcing (ledger = events).
- Archiving, batching writes, avoiding N+1, async work via queues (Celery).

## 7. Architecture

- **DDD**: bounded contexts, aggregates (consistency boundary — e.g. Account), entities vs value
  objects (Money), domain events, ubiquitous language.
- **Microservices**: independent deploy/scale/ownership; costs: network failures, distributed
  data, observability, ops. Start modular monolith unless team/scale demands otherwise.
- Distributed transactions: avoid 2PC; use **saga** (orchestration or choreography) with
  compensating actions + **transactional outbox** to publish events reliably.

## 8. Reliability & delivery

- Failures: timeouts everywhere, retries with exponential backoff + jitter (only if idempotent),
  circuit breakers, bulkheads, graceful degradation, dead-letter queues.
- Deployments: CI (tests, lint, type checks), blue/green, canary, feature flags, backward-compatible
  DB migrations (expand → migrate → contract), fast rollback.
- Observability: logs (structured), metrics (RED/USE), traces; SLOs and alerting on symptoms.

## 9. SDLC (how Revolut describes itself: XP-inspired, every PR reviewed + CI)

Requirements → design (ADR for big decisions) → small PRs with TDD → code review → CI
(unit/integration/contract tests) → deploy behind flags, canary → monitor → iterate.
Testing pyramid: many unit, fewer integration, few E2E. TDD loop: red → green → refactor.

## 10. Phase-3 script (say this when they ask "how would you add a DB?")

1. Tables + constraints that encode the invariants (UNIQUE, CHECK, FK).
2. The critical write as a single atomic SQL statement or a short transaction with ordered row locks.
3. Isolation level chosen and why.
4. Idempotency key for client retries.
5. Repository interface so the in-memory version stays for unit tests; integration tests against
   real Postgres (testcontainers).
6. What breaks at scale and the next step (hot rows, partitioning, replicas, cache).
