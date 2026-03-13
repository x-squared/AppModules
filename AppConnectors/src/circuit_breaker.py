"""Minimal circuit-breaker for protecting unstable synchronous dependencies."""

from __future__ import annotations

from dataclasses import dataclass
from threading import Lock
import time

try:
    from .errors import CircuitBreakerOpenError
except ImportError:  # pragma: no cover - fallback for direct module execution in lightweight test setups.
    from errors import CircuitBreakerOpenError


@dataclass(frozen=True)
class CircuitBreakerConfig:
    failure_threshold: int = 5
    reset_timeout_ms: int = 15000

    def __post_init__(self) -> None:
        if self.failure_threshold <= 0:
            raise ValueError("failure_threshold must be positive")
        if self.reset_timeout_ms <= 0:
            raise ValueError("reset_timeout_ms must be positive")


class CircuitBreaker:
    """Three-state breaker (closed/open/half-open) for call admission."""

    def __init__(self, config: CircuitBreakerConfig | None = None) -> None:
        self._config = config or CircuitBreakerConfig()
        self._state = "closed"
        self._failures = 0
        self._opened_at: float | None = None
        self._lock = Lock()

    def assert_allows_call(self) -> None:
        with self._lock:
            if self._state != "open":
                return
            if self._opened_at is None:
                self._opened_at = time.monotonic()
            elapsed_ms = (time.monotonic() - self._opened_at) * 1000.0
            if elapsed_ms >= self._config.reset_timeout_ms:
                self._state = "half-open"
                return
        raise CircuitBreakerOpenError("Circuit breaker is open")

    def record_success(self) -> None:
        with self._lock:
            self._state = "closed"
            self._failures = 0
            self._opened_at = None

    def record_failure(self) -> None:
        with self._lock:
            self._failures += 1
            if self._state in {"half-open", "closed"} and self._failures >= self._config.failure_threshold:
                self._state = "open"
                self._opened_at = time.monotonic()

    @property
    def state(self) -> str:
        with self._lock:
            return self._state
