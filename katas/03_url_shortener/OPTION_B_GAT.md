# Kata 3 — URL shortener, option B (GAT)

Adapted from the Python Software Engineer Coding Interview exercise. This is an
alternative to the main kata, with concurrency included in the initial task.

## Initial task

Implement a tiny, in-memory URL shortener:

- `shorten(long_url) -> short_code` accepts a non-empty URL and returns a code.
  Define and document your URL validation rules, such as requiring `http://` or
  `https://`.
- `resolve(short_code) -> long_url` returns the original URL. Define what happens
  for an unknown code: return `None` or raise an exception.
- Repeated calls with the same URL may return the same code or a new one, but
  every returned code must resolve to the original URL.
- Support concurrent calls to both operations without losing or corrupting
  mappings. Handle code collisions without overwriting an existing URL.
- Keep all data in memory; do not use a database or external service.
- Write automated functional tests and at least one test exercising concurrent use.

Questions to ask:

- What are the code length and alphabet? Must codes be unpredictable?
- What counts as a valid URL? What should an unknown code return?
- Should repeated URLs reuse a code? What happens if a generated code collides?

---
<!-- STOP. -->

## Follow-ups

1. Add a different short-code generation strategy. How can strategies be swapped
   and configured without changing the service?
2. Add a configurable TTL. What happens when a code expires? Discuss storage,
   cleanup and how expiration interacts with concurrent requests.

## Review checklist

- Tests cover round trips, distinct URLs, unknown codes and concurrent use;
  all returned codes still resolve correctly.
- Shared state and code generation are protected appropriately; collisions do
  not overwrite mappings.
- The service has a clear interface, useful types and small, focused methods.
  Consider dependency injection and how storage or code generation could change.
- Expiration is testable, ideally with an injectable clock rather than sleeps.
