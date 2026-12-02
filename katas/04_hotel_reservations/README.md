# Kata 4 — Hotel reservations

> The variant your recruiter mentioned ("we only have 10 rooms").

## Phase 1 — MVP (15 min)

A hotel has a fixed number of identical rooms (e.g. 10).

- Book a stay for a guest from a check-in date to a check-out date (check-out night not included).
- A booking is rejected if, on any night of the stay, all rooms are already taken.
- Cancel a booking.

Questions to ask:
- Are rooms identical, or do guests book a specific room/type?
- Date rules: check-out after check-in? Bookings in the past? Max stay length?
- What does a booking return — an id? What does cancel take?
- Can one guest hold several bookings?

---
<!-- STOP. -->

## Phase 2 — Concurrency (15 min)

- Bookings arrive concurrently from many threads. The hotel must never be overbooked on any night.
- Prove it: e.g. 50 threads try to book the same night in a 10-room hotel → exactly 10 succeed.
- Cancelling twice must not free two rooms.

---
<!-- STOP. -->

## Phase 3 — Discussion (5 min)

- Schema in PostgreSQL. Show the SQL that reserves a night safely
  (hint: a per-night inventory row + conditional `UPDATE ... WHERE booked < capacity`).
- Optimistic vs pessimistic here; what happens on a hot date (New Year's Eve)?
- Holds that expire if payment doesn't arrive in 10 minutes — how?
