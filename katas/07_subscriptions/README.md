# Kata 7 — Subscriptions

Inspired by a [candidate report](https://www.reddit.com/r/cscareerquestionsEU/comments/1wya14x/failed_revoluts_build_it_livecoding_round/).
The stages below are practice adaptations; details were not fully specified in the report.

## Phase 1 — MVP (15 min)

- Start a subscription with a user ID, plan and start date. A user may have at
  most one active subscription.
- Retrieve a user's subscription, including its monthly price and next billing
  date, one calendar month after the start date. Use `Decimal` or integer minor
  units for prices.
- Test duplicate subscriptions, unknown users, price and the complete billing
  date, including a month-end case. Define your month-end policy explicitly.

Questions to ask: How are plans and prices supplied? What happens for an unknown
user or duplicate request? How should January 31 behave in February?

---
<!-- STOP. -->

## Phase 2 — Concurrency + lifecycle (15 min)

- Concurrent attempts to start subscriptions for the same user must leave at most
  one active subscription. Test the outcome and explain the check-then-act race.
- Add cancellation and define whether a user can subscribe again afterward.
  Test repeated cancellation and concurrent start/cancel behaviour.

---
<!-- STOP. -->

## Phase 3 — Discussion (5 min)

- Design the database schema and enforce one active subscription per user even
  across service instances. Discuss a partial unique index where supported.
- Compare a uniqueness constraint for concurrent inserts with optimistic locking
  for updates. What errors should a caller see and when is a retry appropriate?
- Discuss useful metrics and logs without exposing unnecessary customer data.
