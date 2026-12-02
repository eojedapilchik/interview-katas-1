# Kata 6 — Shopping cart

Inspired by a [candidate report](https://www.reddit.com/r/cscareerquestionsEU/comments/1vth7g5/build_it_coding_round_with_revolut_what_in_the/).
The stages below are practice adaptations; details were not fully specified in the report.

## Phase 1 — MVP (15 min)

- A user can have multiple carts. Create a cart, add products, list its items and
  calculate its total.
- Adding a product already in the cart increases its quantity.
- Use integer minor units or `Decimal` for money. Test totals and cart isolation.

Questions to ask: Where does the price come from? Is it captured when added or
looked up later? What happens for unknown carts, invalid quantities or currencies?

---
<!-- STOP. -->

## Phase 2 — Changes + concurrency (15 min)

- Set an item's quantity and remove an item. Define what setting zero means.
- A customer can update a cart from mobile and web simultaneously. Avoid lost
  updates and test concurrent additions to the same item, plus independent carts.
- Explain the scope of the lock and which operations must be atomic.

---
<!-- STOP. -->

## Phase 3 — Discussion (5 min)

- Sketch carts and cart items tables, keys and a uniqueness constraint. Walk
  through the SQL for adding an item concurrently, including row locking or an upsert.
- Which index helps fetch a cart's items? What are the costs of a composite index?
- Discuss deployment and backwards-compatible schema changes.
