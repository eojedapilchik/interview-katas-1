# 1. Python, pytest and TDD

## Goal

Write a small tested API without searching for syntax. Use only Python's standard library and pytest. Refresh classes, dictionaries, exceptions, type hints, `Decimal`, and `dataclass` as needed.

## Pytest essentials

A file named `test_*.py` contains functions named `test_*`. Use plain `assert`; pytest reports mismatched values. `pytest.raises` checks errors, `parametrize` runs a behavior against several inputs, and a fixture creates fresh state for each test. See [test_examples.py](test_examples.py), then run:

```bash
pytest practice/01_pytest -v
pytest practice/01_pytest/test_examples.py::test_rejects_non_positive -v
pytest practice/01_pytest -x    # stop on first failure
```

TDD loop: write one failing test; run it and read the failure; implement the smallest behavior; run again; refactor while green. Repeat. Check the behavior through the public API rather than asserting internal dictionaries.

## Drills

1. Implement `Wallet` with `deposit`, `withdraw`, and `balance`. Start at zero, reject amounts <= 0, and prevent negative balances. Decide what exceptions mean. Write a test before each behavior.
2. Add parameterized invalid inputs, a fixture for a fresh wallet, and tests for exact balance and insufficient funds. Use `Decimal('0.10')`, not `Decimal(0.1)`; explain why binary floating point is unsuitable for exact money.
3. Implement `is_valid_stay(check_in, check_out)` with `datetime.date`; checkout must be later. Test the boundary and adjacent dates.
4. In PyCharm, configure the interpreter and pytest, run a single test and rerun it after an edit. Time yourself doing all four actions.

**Ready to advance:** you can make a failing test pass, diagnose a traceback, and use a fixture and parameterization without copying.
