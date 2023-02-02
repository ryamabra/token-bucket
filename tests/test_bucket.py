import time
import threading
import pytest
from token_bucket import TokenBucket


def test_starts_full():
    b = TokenBucket(capacity=10, rate=1)
    assert b.tokens == pytest.approx(10, abs=0.01)


def test_consume_drains():
    b = TokenBucket(capacity=5, rate=1)
    assert b.consume(3)
    assert b.tokens == pytest.approx(2, abs=0.01)


def test_rejects_when_empty():
    b = TokenBucket(capacity=2, rate=1)
    assert b.consume(2)
    assert not b.consume(1)


def test_refills_over_time():
    b = TokenBucket(capacity=10, rate=100)
    b.consume(10)
    time.sleep(0.05)
    assert b.tokens > 3


def test_never_exceeds_capacity():
    b = TokenBucket(capacity=5, rate=1000)
    time.sleep(0.05)
    assert b.tokens == pytest.approx(5, abs=0.01)


def test_oversized_request_raises():
    b = TokenBucket(capacity=5, rate=1)
    with pytest.raises(ValueError):
        b.consume(6)


def test_rejects_bad_params():
    with pytest.raises(ValueError):
        TokenBucket(capacity=0, rate=1)
    with pytest.raises(ValueError):
        TokenBucket(capacity=1, rate=0)


def test_thread_safety():
    b = TokenBucket(capacity=100, rate=0.0001)
    granted = []
    lock = threading.Lock()

    def worker():
        if b.consume(1):
            with lock:
                granted.append(1)

    threads = [threading.Thread(target=worker) for _ in range(200)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(granted) == 100


def test_acquire_timeout():
    b = TokenBucket(capacity=1, rate=0.5)
    b.consume(1)
    assert not b.acquire(1, timeout=0.1)


def test_acquire_succeeds_after_refill():
    b = TokenBucket(capacity=1, rate=50)
    b.consume(1)
    assert b.acquire(1, timeout=1.0)
