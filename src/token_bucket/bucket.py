"""Thread-safe token bucket rate limiter."""

import threading
import time


class TokenBucket:
    """Refills at `rate` tokens/second up to `capacity`.

    Tokens are computed lazily on access rather than by a background
    timer, so an idle bucket costs nothing.
    """

    def __init__(self, capacity, rate):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        if rate <= 0:
            raise ValueError("rate must be positive")
        self.capacity = float(capacity)
        self.rate = float(rate)
        self._tokens = float(capacity)
        self._last = time.monotonic()
        self._lock = threading.Lock()

    def _refill(self):
        now = time.monotonic()
        elapsed = now - self._last
        self._last = now
        self._tokens = min(self.capacity, self._tokens + elapsed * self.rate)

    def consume(self, tokens=1.0):
        """Take `tokens` if available. Returns False without blocking."""
        if tokens > self.capacity:
            raise ValueError("request exceeds bucket capacity")
        with self._lock:
            self._refill()
            if self._tokens >= tokens:
                self._tokens -= tokens
                return True
            return False

    def wait_time(self, tokens=1.0):
        """Seconds until `tokens` would be available. 0.0 if available now."""
        with self._lock:
            self._refill()
            return max(0.0, (tokens - self._tokens) / self.rate)

    def acquire(self, tokens=1.0, timeout=None):
        """Block until tokens are available or timeout elapses."""
        deadline = None if timeout is None else time.monotonic() + timeout
        while True:
            if self.consume(tokens):
                return True
            delay = self.wait_time(tokens)
            if deadline is not None:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return False
                delay = min(delay, remaining)
            time.sleep(max(delay, 0.001))

    @property
    def tokens(self):
        with self._lock:
            self._refill()
            return self._tokens

    def __repr__(self):
        return "TokenBucket(capacity=%s, rate=%s)" % (self.capacity, self.rate)
