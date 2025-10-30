# Token-Bucket Rate Limiter (with Testable Clock)

A precise, testable implementation of a **token-bucket rate limiter**.

- **Algorithm**: standard token bucket (capacity, fill_rate tokens/sec)
- **Boundary precision**: exact behavior when tokens hit zero or refill to capacity
- **Deterministic tests**: injectable clock for reliable unit tests
- **Tooling**: pytest, black, flake8, mypy; Makefile; GitHub Actions CI; dev.sh onboarding

## Usage

```python
from token_bucket import TokenBucket, FakeClock

clock = FakeClock()
bucket = TokenBucket(capacity=10.0, fill_rate=5.0, clock=clock)  # tokens/sec
allowed = bucket.allow()  # True (starts full)
clock.advance(1.0)
allowed = bucket.allow(5)  # True after 1s refill
```

## Run tests

```bash
make test
```
