# 3. Transactions, invariants and money

An **invariant** is a rule that must hold after every completed operation: balance is non-negative; a transfer preserves the sum of balances; bookings never exceed capacity. List these before designing locks or tests.

Atomicity means all effects of a transfer happen or none do. In memory, validate and update both accounts under the same lock (or acquire both locks in a fixed order); make sure an exception cannot leave a partial update. A lock only coordinates threads in one process: it is not a database transaction and does not provide durability or cross-process protection.

A client can time out after an operation succeeds and retry. An idempotency key lets the service recognize the same logical request and return its original result instead of applying it again. Define how you handle reuse of a key with different parameters. In a database, record the key and result atomically with the effect, with a unique constraint.

## Drills

1. Build on your wallet: transfer between accounts. Test success, insufficient funds, invalid amounts, nonexistent accounts, and same-account behavior. Assert both balances after each failure.
2. Start opposite-direction transfers concurrently. Assert every worker finishes and total money is conserved. Discuss why acquiring account locks in arbitrary order can deadlock.
3. Add an operation key to deposits or transfers; retry the same request and verify it is applied once. Test simultaneous requests with the same key and reuse with different parameters.
4. Explain ACID in your own words. Distinguish application validation from DB constraints, and process-local locking from database isolation.

**Ready to advance:** you can explain and test all-or-nothing behavior, conservation, and retries without assuming a thread lock survives a process restart.
