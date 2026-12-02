# Kata 3 — URL shortener

For a similar exercise from another company, try [option B](OPTION_B_GAT.md).

## Phase 1 — MVP (15 min)

- `shorten(url)` returns a short code.
- `resolve(code)` returns the original URL.
- Shortening the same URL twice returns the same code.
- Reject invalid URLs.

Questions to ask:
- Code length / alphabet? Must codes be unguessable, or just short?
- What counts as a valid URL (scheme required? http/https only)?
- Unknown code → exception or None?

---
<!-- STOP. -->

## Phase 2 — Features + concurrency (15 min)

- Users can request a custom alias. Aliases must be unique.
- Links can expire (optional TTL). An expired link does not resolve.
- Called from many threads: two concurrent `shorten()` calls must never produce the same code,
  and two concurrent calls for the same URL must return the same code.

Tip: make time injectable (pass a clock) so expiry is testable without `sleep`.

---
<!-- STOP. -->

## Phase 3 — Discussion (5 min)

- Storage schema and indexes. How do you generate codes across many nodes without collisions
  (DB sequence + base62, pre-allocated ranges, random + unique constraint + retry)?
- Read-heavy traffic: caching (Redis), 301 vs 302, analytics without slowing redirects.
