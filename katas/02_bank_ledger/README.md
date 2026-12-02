# Kata 2 — Bank accounts & transfers

## Phase 1 — MVP (15 min)

Build an in-memory banking service.

- Open an account (with an id).
- Deposit money into an account.
- Withdraw money from an account; the balance can never go negative.
- Query an account's balance.

Questions to ask:
- Currency? Single currency or multi? What precision? (Say: `Decimal`, never `float`.)
- Are zero/negative amounts valid?
- Overdraft allowed? What's the error when funds are insufficient?
- Do accounts start at zero? Can an account be opened twice?

---
<!-- STOP. -->

## Phase 2 — Transfers + concurrency (15 min)

- Transfer money between two accounts. It's all-or-nothing.
- Many threads deposit, withdraw and transfer concurrently. Money must never be created or
  destroyed and no balance may go negative.
- Two threads transferring A→B and B→A at the same time must not deadlock.
- Bonus: a client may retry a transfer (network timeout). The same transfer must not be applied
  twice.

---
<!-- STOP. -->

## Phase 3 — Discussion (5 min)

- Move this to PostgreSQL. Show the tables and the SQL of a transfer.
- Pessimistic vs optimistic locking here — which and why?
- Which isolation level? What anomaly would bite you under Read Committed with a naive
  read-then-write?
- How would you keep an audit trail (double-entry ledger)?
