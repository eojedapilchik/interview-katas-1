# 4. Database and locking

These SQL examples use PostgreSQL syntax. Read them as discussion exercises; placeholders such as `:id` are illustrative, not directly runnable in `psql`. The existing [Q&A notes](../../notes/qa_cheatsheet.md) provide a compact reference. For authoritative details consult the [PostgreSQL isolation](https://www.postgresql.org/docs/current/transaction-iso.html), [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html), and [indexes](https://www.postgresql.org/docs/current/indexes.html) documentation.

## Start with a transaction

For an account transfer, identify accounts and balances, foreign keys, positive amounts and non-negative balance constraints. In one short transaction, lock both account rows in a consistent order, validate funds, update both, write the audit/idempotency record, and commit. Roll back on any error. A single conditional update is useful for a one-row invariant:

```sql
UPDATE room_nights SET booked = booked + 1
WHERE hotel_id = :hotel AND night = :night AND booked < capacity;
```

One affected row means success; zero could mean full **or a missing row**, so distinguish these if the API requires it. Booking multiple nights must succeed or roll back as a single transaction. Add `CHECK` and `UNIQUE` constraints as appropriate.

## Pessimistic and optimistic concurrency

- **Pessimistic:** lock the existing rows before making a decision, for example `SELECT ... FOR UPDATE` within a transaction. Competing updates wait or fail depending on options. Keep transactions short, acquire rows consistently and handle deadlocks. A missing row is not protected by a row lock; use an appropriate uniqueness constraint or another design for concurrent inserts.
- **Optimistic:** read a value and version; update only if the version is unchanged: `UPDATE accounts SET balance = :new, version = version + 1 WHERE id = :id AND version = :old_version`. Zero rows means a conflict *or missing row*. On conflict, reread and retry the whole decision as appropriate, with bounded retries; a business rejection is not automatically retryable. The update still takes a database row lock while executing; the approach avoids holding a lock during the preceding application work.
- Compare contention, blocking, retry cost, and correctness. A version column alone does not enforce invariants spanning other rows. A unique constraint is a natural backstop for duplicate creation.

## Isolation levels

| Level | Standard minimum | PostgreSQL behavior and trade-off |
|---|---|---|
| Read uncommitted | Dirty reads permitted | Behaves as read committed. |
| Read committed | No dirty reads | Default; each statement gets a fresh snapshot. Repeated reads can differ; protect multi-step invariants explicitly. |
| Repeatable read | No dirty or non-repeatable reads; standard permits phantoms | PostgreSQL uses a transaction snapshot and prevents phantoms, but write skew is possible; concurrent updates may require retry. |
| Serializable | Equivalent to some serial execution for committed transactions | PostgreSQL detects dangerous conflicts and can abort a transaction; retry the entire transaction. More coordination/retries can cost throughput. |

Define out loud: dirty read (uncommitted value), non-repeatable read (same row changes between reads), phantom (same predicate yields a different set), lost update (one update overwrites another), and write skew (transactions make individually valid changes to different rows that jointly violate an invariant). Isolation does not replace constraints or correct transaction boundaries.

## Drills

1. Draw a two-transaction timeline for a lost update. Show both an atomic SQL update and a version-based update; explain how a failed version check is handled.
2. Draw two doctors each deciding to go off call based on the other; explain write skew and why locking only the row each changes is insufficient. Discuss serializable retries or locking a common invariant boundary.
3. Design a reservation schema for multiple nights. Explain transaction boundaries, uniqueness, constraints, ordered locks, rollback and concurrency tests against a real DB.
4. A query is slow: identify p95/p99, throughput, errors and saturation; inspect the query plan, indexes, lock waits, CPU/I/O and connection pool. Propose a measurement and one change, then measure again. Explain index read benefits versus write/storage costs.
5. Compare partitioning a table with sharding across databases; explain regional placement, hot shards, cross-shard operations and data residency as trade-offs, not assumptions about a particular company. Explain read replicas and replication lag, then CQRS and eventual consistency.

**Ready to advance:** you can sketch a short transaction, describe two isolation anomalies with timelines, compare locking strategies, and say when a retry is necessary.
