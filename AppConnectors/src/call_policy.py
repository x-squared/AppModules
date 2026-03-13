"""Retry/timeout policy definitions for sync connector calls."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CallPolicy:
    """Policy for synchronous upstream calls."""

    timeout_ms: int = 3000
    max_attempts: int = 3
    base_backoff_ms: int = 150
    max_backoff_ms: int = 2000
    jitter_ratio: float = 0.2
    idempotent: bool = True

    def __post_init__(self) -> None:
        if self.timeout_ms <= 0:
            raise ValueError("timeout_ms must be positive")
        if self.max_attempts <= 0:
            raise ValueError("max_attempts must be positive")
        if self.base_backoff_ms < 0:
            raise ValueError("base_backoff_ms must be non-negative")
        if self.max_backoff_ms < self.base_backoff_ms:
            raise ValueError("max_backoff_ms must be >= base_backoff_ms")
        if not 0 <= self.jitter_ratio <= 1:
            raise ValueError("jitter_ratio must be in [0, 1]")
