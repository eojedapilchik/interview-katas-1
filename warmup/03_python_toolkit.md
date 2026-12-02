# 03 — Python toolkit for the katas

The stuff you'll type in every kata. Have it at your fingertips so you don't spend time looking it up.

## dataclasses

```python
from dataclasses import dataclass, field

@dataclass(frozen=True)          # immutable + hashable → value objects (Money, Booking)
class Booking:
    id: int
    guest: str
    nights: tuple[str, ...] = ()

@dataclass                       # mutable entity
class Account:
    id: str
    balance: Decimal = Decimal("0")
    history: list[str] = field(default_factory=list)   # NEVER `= []` (shared between instances)
    lock: threading.Lock = field(default_factory=threading.Lock, repr=False, compare=False)
```

`__post_init__(self)` for validation. `dataclasses.replace(obj, field=new)` for copies of
frozen objects.

## Money: Decimal, never float

```python
from decimal import Decimal, ROUND_HALF_EVEN
Decimal("0.10")            # from str, never Decimal(0.1): that keeps the float error
amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
Decimal("1.50") == Decimal("1.5")   # True
```

Alternative to mention: integer minor units (cents). Simple and fast, common in payments.

## Exceptions: a small hierarchy

```python
class BookingError(Exception): ...
class NoAvailabilityError(BookingError): ...
class BookingNotFoundError(BookingError): ...

raise BookingNotFoundError(booking_id)
raise AccountNotFoundError(account_id) from None   # hide the KeyError chain
```

Errors for business rules, `ValueError` for malformed input. Say why you chose exceptions
over returning `None`/`False` (explicit, can't be ignored silently).

## collections

```python
from collections import defaultdict, Counter, deque, OrderedDict

booked = defaultdict(int); booked[night] += 1        # no KeyError
stock = Counter(); stock["apple"] += 5; stock["x"]   # missing → 0
window = deque(maxlen=100)                           # sliding window (rate limiter)
q = deque(); q.append(x); q.popleft()                # O(1) FIFO (list.pop(0) is O(n))
lru = OrderedDict(); lru.move_to_end(k); lru.popitem(last=False)   # LRU cache
```

`heapq` for priority queues / "next expiring": `heappush(h, (expires_at, key))`, `heappop(h)`.

## itertools / ids

```python
import itertools, uuid
ids = itertools.count(1); next(ids)      # 1, 2, 3 … (call it under your lock)
uuid.uuid4().hex                          # unique id without coordination
```

## Typing that reads well (don't overdo it live)

```python
from typing import Protocol, Callable, Iterable, Mapping

class Strategy(Protocol):                 # structural interface, no inheritance needed
    def choose(self, items: list[str]) -> str: ...

Clock = Callable[[], float]
def __init__(self, clock: Clock = time.monotonic): ...
```

Use `X | None` (3.10+), `list[str]`, `dict[str, int]`.

## Time

- `time.monotonic()` for durations/TTLs (never goes backwards).
- `time.time()` / `datetime.now(timezone.utc)` for wall-clock timestamps. Always timezone-aware UTC.
- `datetime.date`, `timedelta(days=1)`, `(d2 - d1).days` for hotel nights.

## Validation snippets

```python
if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:   # bool is an int subclass!
    raise ValueError("quantity must be a positive integer")
if not name or not name.strip(): raise ValueError("name required")
from urllib.parse import urlparse
p = urlparse(url); ok = p.scheme in ("http", "https") and bool(p.netloc)
```

## Encapsulation habits interviewers notice

- `_private` attributes; public methods are the API.
- Return copies of internal collections.
- Constructor arguments for limits (`capacity=10`) instead of magic numbers.
- Small methods, intention-revealing names, no premature abstractions.
