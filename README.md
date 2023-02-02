# token-bucket

A thread-safe token bucket rate limiter in pure Python, no dependencies.

## How it works

The bucket holds up to `capacity` tokens and refills at `rate` tokens per
second. Each request consumes tokens; if there are not enough, it is
rejected. This allows short bursts up to `capacity` while enforcing a
long-run average of `rate`.

Refill is computed lazily from elapsed monotonic time rather than by a
background thread, so an idle bucket costs nothing and there is no timer to
manage. Monotonic time is used so that system clock adjustments cannot cause
the bucket to over- or under-refill.

## Usage

```python
from token_bucket import TokenBucket

# 10 requests/sec sustained, bursts up to 20
bucket = TokenBucket(capacity=20, rate=10)

if bucket.consume(1):
    handle_request()
else:
    return 429

# Or block until a slot opens
bucket.acquire(1, timeout=5.0)
```

## API

| Method | Description |
|---|---|
| `consume(tokens=1)` | Take tokens if available. Non-blocking, returns bool. |
| `acquire(tokens=1, timeout=None)` | Block until available or timeout. |
| `wait_time(tokens=1)` | Seconds until tokens would be available. |
| `tokens` | Current token count (property). |

## Tests

```bash
pip install -e ".[dev]"
pytest
```
