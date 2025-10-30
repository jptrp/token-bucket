from __future__ import annotations
from typing import Callable
import time


class TokenBucket:
    """Token-bucket rate limiter.
    capacity: maximum number of tokens in the bucket
    fill_rate: tokens added per second
    clock: callable returning current time in seconds (float)
    """

    __slots__ = ("capacity", "fill_rate", "tokens", "last_refill", "clock")

    def __init__(
        self, capacity: float, fill_rate: float, clock: Callable[[], float] = time.time
    ) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be > 0")
        if fill_rate <= 0:
            raise ValueError("fill_rate must be > 0")
        self.capacity: float = float(capacity)
        self.fill_rate: float = float(fill_rate)
        self.tokens: float = float(capacity)  # start full
        self.clock: Callable[[], float] = clock
        self.last_refill: float = float(clock())

    def _refill(self, now: float) -> None:
        elapsed = now - self.last_refill
        if elapsed <= 0.0:
            return
        added = elapsed * self.fill_rate
        new_tokens = self.tokens + added
        self.tokens = new_tokens if new_tokens <= self.capacity else self.capacity
        self.last_refill = now

    def allow(self, tokens: float = 1.0) -> bool:
        """Attempt to consume `tokens` tokens (default 1).
        Returns True if allowed, False otherwise.
        """
        now = float(self.clock())
        self._refill(now)
        if tokens <= 0:
            return True
        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        return False

    def available(self) -> float:
        now = float(self.clock())
        self._refill(now)
        return self.tokens


class FakeClock:
    __slots__ = ("_now",)

    def __init__(self, start: float = 0.0) -> None:
        self._now: float = float(start)

    def __call__(self) -> float:
        return self._now

    def advance(self, seconds: float) -> None:
        if seconds < 0:
            raise ValueError("cannot advance clock backwards")
        self._now += float(seconds)
