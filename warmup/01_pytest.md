# 01 — pytest refresher

Every snippet here is in `warmup/examples/test_pytest_examples.py`. Run it with `-v` and read along.

## 1. Discovery and running

- Files `test_*.py` or `*_test.py`; functions `test_*`; classes `Test*` (no `__init__`).
- Plain `assert`. pytest rewrites asserts to show both sides on failure, so you don't need
  `assertEqual`.

```bash
pytest                       # everything under testpaths
pytest path/test_x.py        # one file
pytest path/test_x.py::test_name
pytest -k "transfer and not concurrent"   # by name expression
pytest -x                    # stop at first failure   (use this live)
pytest --lf                  # rerun only last failures
pytest -v / -q               # verbose / quiet
pytest -s                    # show print() output
```

In PyCharm: green arrow in the gutter = run that test. `Ctrl+Shift+F10` (macOS `Ctrl+Shift+R`)
runs the test at the caret, `Shift+F10` (macOS `Ctrl+R`) reruns the last one.

## 2. Asserting exceptions

```python
with pytest.raises(InsufficientFundsError):
    account.withdraw(Decimal("100"))

with pytest.raises(ValueError, match="positive"):   # regex on the message
    account.deposit(Decimal("-1"))

with pytest.raises(BankError) as exc_info:          # inspect it afterwards
    bank.transfer("A", "A", 1)
assert exc_info.value.args[0] == "A"
```

`pytest.raises(Base)` also passes for subclasses. That's why a small exception hierarchy
(`BankError` → `InsufficientFundsError`) is nice.

## 3. Fixtures = setup you inject by parameter name

```python
@pytest.fixture
def bank():
    b = Bank()
    b.open_account("A")
    return b                 # or `yield b` and put teardown after the yield

def test_deposit(bank):      # pytest sees the name `bank` and calls the fixture
    bank.deposit("A", 10)
```

- Default scope is `function`: a fresh object per test. Keep it that way for in-memory state.
- Fixtures can use other fixtures. Shared fixtures go in `conftest.py` (auto-discovered,
  never imported).
- Built-ins worth knowing: `tmp_path` (temporary dir), `monkeypatch` (patch attrs/env),
  `capsys` (captured stdout).

## 4. Parametrize = one test, many cases

```python
@pytest.mark.parametrize("amount", ["0", "-5", "1.001"])
def test_rejects_invalid_amount(bank, amount):
    with pytest.raises(InvalidAmountError):
        bank.deposit("A", amount)

@pytest.mark.parametrize("n, expected", [(0, "0"), (61, "Z"), (62, "10")])
def test_base62(n, expected):
    assert encode(n) == expected

# readable ids in the output:
@pytest.mark.parametrize("a, b", [(1, 2), (3, 4)], ids=["small", "bigger"])
```

Live tip: write the happy path test, then parametrize the edge cases in one go. It's quick and
shows you thought about them.

## 5. Controlling time and randomness (deterministic tests)

Never `time.sleep()` in a test to make something expire. **Inject** the dependency:

```python
class FakeClock:
    def __init__(self, now=0.0): self.now = now
    def __call__(self): return self.now

def test_expires():
    clock = FakeClock()
    cache = Cache(clock=clock)          # production default: time.monotonic
    cache.put("k", "v", ttl=60)
    clock.now += 61
    assert cache.get("k") is None
```

Same for randomness: accept `rng: random.Random` and pass `random.Random(42)` in tests.
If you didn't inject it, `monkeypatch.setattr(module, "time", fake)` is the fallback.
Injection is the cleaner design and the answer interviewers like.

## 6. Mocks: use sparingly

`unittest.mock` is in the standard library and that's enough:

```python
from unittest.mock import Mock
notifier = Mock()
service = BookingService(notifier=notifier)
service.book(...)
notifier.send.assert_called_once_with("ana", ANY)
```

For in-memory katas you rarely need mocks: test behaviour through the public API. Mock only
external boundaries (notifier, payment gateway, clock).

## 7. TDD rhythm for the live session

1. Write **one** failing test for the smallest next behaviour. Run it and see it red. Say "red".
2. Write the minimum code to make it green. Run it.
3. Refactor if it's ugly (rename, extract). Run it again.
4. Next behaviour.

You don't need 100% strict TDD under time pressure. A credible compromise: test first for the
core rule, then write code and edge-case tests together. What matters is that **everything ends
up tested and you run the tests often**.

## 8. Test naming and structure

- Name = behaviour: `test_rejects_booking_when_night_is_full`, not `test_book_2`.
- Arrange / Act / Assert, separated by blank lines.
- One behaviour per test (several asserts are fine if they check one outcome).
