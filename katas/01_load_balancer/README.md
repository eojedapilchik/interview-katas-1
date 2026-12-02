# Kata 1 — Load balancer / service registry

> The most frequently reported Revolut live-coding task.

## Phase 1 — MVP (15 min)

Build a load balancer that keeps a registry of backend instances (addresses like `"10.0.0.1:8080"`).

- Register an instance.
- An instance must not be registered twice.
- No more than 10 instances may be registered.
- `get()` returns one registered instance, chosen at random.

Questions you should ask before coding (and decide out loud if they don't answer):
- What identifies an instance? Plain string, or host+port? Do we validate the format?
- What happens on duplicate / when full — exception or return value?
- What should `get()` do when there are no instances?
- Can instances be removed?

---
<!-- STOP. Don't read below until phase 1 is green. -->

## Phase 2 — Strategies + concurrency (15 min)

- Support a second selection strategy: **round-robin**. The strategy is chosen when the
  balancer is created.
- Instances can be unregistered.
- The balancer is used by many threads at once. Registering must never exceed the limit or
  create duplicates under concurrent calls; round-robin must stay consistent.
- Prove it with a test that runs many registrations in parallel.

---
<!-- STOP. -->

## Phase 3 — Discussion (5 min)

- The registry must survive restarts and be shared by several balancer nodes. How do you store it?
  How do you enforce "max 10" and "no duplicates" in the DB?
- How would you add health checks and remove dead instances?
- Round-robin across several balancer nodes — is a shared counter worth it?
