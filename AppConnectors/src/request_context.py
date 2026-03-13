"""Correlation and deadline context for synchronous connector calls."""

from __future__ import annotations

from dataclasses import dataclass
import time
import uuid


@dataclass(frozen=True)
class RequestContext:
    correlation_id: str
    deadline_monotonic: float | None = None

    @classmethod
    def create(cls, *, timeout_ms: int | None = None, correlation_id: str | None = None) -> "RequestContext":
        deadline_monotonic = None
        if timeout_ms is not None:
            deadline_monotonic = time.monotonic() + (timeout_ms / 1000.0)
        return cls(correlation_id=correlation_id or str(uuid.uuid4()), deadline_monotonic=deadline_monotonic)

    def remaining_timeout_seconds(self, *, default_timeout_ms: int) -> float:
        if self.deadline_monotonic is None:
            return default_timeout_ms / 1000.0
        remaining = self.deadline_monotonic - time.monotonic()
        return max(0.0, remaining)
