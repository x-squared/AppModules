"""Shared synchronous call gateway with timeout/retry/circuit semantics."""

from __future__ import annotations

from collections.abc import Callable
import random
import time
from typing import TypeVar

try:
    from .call_policy import CallPolicy
    from .circuit_breaker import CircuitBreaker
    from .errors import CallTimeoutError, ConnectorError, NonRetryableCallError, RetryableCallError
    from .request_context import RequestContext
except ImportError:  # pragma: no cover - fallback for direct module execution in lightweight test setups.
    from call_policy import CallPolicy
    from circuit_breaker import CircuitBreaker
    from errors import CallTimeoutError, ConnectorError, NonRetryableCallError, RetryableCallError
    from request_context import RequestContext

T = TypeVar("T")
CallFn = Callable[[float], T]
ObserveFn = Callable[..., None]


def _backoff_seconds(*, attempt_index: int, policy: CallPolicy) -> float:
    raw_ms = min(policy.max_backoff_ms, policy.base_backoff_ms * (2**attempt_index))
    jitter = raw_ms * policy.jitter_ratio
    low = max(0.0, raw_ms - jitter)
    high = raw_ms + jitter
    return random.uniform(low, high) / 1000.0


def execute(
    *,
    endpoint: str,
    call_fn: CallFn[T],
    policy: CallPolicy,
    context: RequestContext | None = None,
    circuit_breaker: CircuitBreaker | None = None,
    observe_attempt: ObserveFn | None = None,
) -> T:
    """Execute a sync call with timeout budget, retry, and optional breaker."""
    ctx = context or RequestContext.create(timeout_ms=policy.timeout_ms)
    breaker = circuit_breaker

    last_error: Exception | None = None
    for attempt in range(1, policy.max_attempts + 1):
        if breaker is not None:
            breaker.assert_allows_call()

        timeout_seconds = ctx.remaining_timeout_seconds(default_timeout_ms=policy.timeout_ms)
        if timeout_seconds <= 0:
            timeout_error = CallTimeoutError(f"Deadline exceeded before calling endpoint={endpoint}")
            if breaker is not None:
                breaker.record_failure()
            raise timeout_error

        started = time.monotonic()
        try:
            result = call_fn(timeout_seconds)
            elapsed_ms = (time.monotonic() - started) * 1000.0
            if elapsed_ms > (timeout_seconds * 1000.0):
                raise CallTimeoutError(f"Call exceeded timeout on endpoint={endpoint}")
            if observe_attempt is not None:
                observe_attempt(
                    endpoint=endpoint,
                    correlation_id=ctx.correlation_id,
                    attempt=attempt,
                    duration_ms=elapsed_ms,
                    result="success",
                    error_class=None,
                )
            if breaker is not None:
                breaker.record_success()
            return result
        except NonRetryableCallError:
            if breaker is not None:
                breaker.record_failure()
            raise
        except Exception as exc:  # noqa: BLE001
            elapsed_ms = (time.monotonic() - started) * 1000.0
            if observe_attempt is not None:
                observe_attempt(
                    endpoint=endpoint,
                    correlation_id=ctx.correlation_id,
                    attempt=attempt,
                    duration_ms=elapsed_ms,
                    result="error",
                    error_class=exc.__class__.__name__,
                )
            if breaker is not None:
                breaker.record_failure()

            retryable = isinstance(exc, RetryableCallError | CallTimeoutError)
            if isinstance(exc, ConnectorError):
                retryable = isinstance(exc, RetryableCallError | CallTimeoutError)
            if not policy.idempotent:
                retryable = False
            if attempt >= policy.max_attempts or not retryable:
                raise
            last_error = exc
            time.sleep(_backoff_seconds(attempt_index=attempt - 1, policy=policy))

    if last_error is not None:
        raise last_error
    raise RuntimeError("execute reached unexpected state")
