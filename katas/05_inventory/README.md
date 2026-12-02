# Kata 5 — Warehouse / inventory service

> Reported in a 2026 "Build It" round.

## Phase 1 — MVP (15 min)

- Add stock for a product (SKU) — quantity.
- Query available stock for a SKU.
- Remove stock (e.g. damaged goods); stock can never go negative.

Questions to ask:
- Unknown SKU on read → 0 or error?
- Integer quantities only? Max?
- Multiple warehouses or one?

---
<!-- STOP. -->

## Phase 2 — Orders + concurrency (15 min)

- Reserve stock for an order containing several SKUs. All-or-nothing: if one line can't be
  satisfied, nothing is reserved.
- An order can be released (cancelled) — its reservation returns to available stock.
- Concurrent orders must never oversell. Releasing the same order twice must be harmless.

---
<!-- STOP. -->

## Phase 3 — Discussion (5 min)

- Tables and the SQL for an all-or-nothing multi-SKU reservation. Lock ordering?
- Reserved vs committed stock (order shipped) — how do you model it?
- Flash sale on one SKU: hot-row contention. Options?
