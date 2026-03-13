"""Technical error types for shared synchronous connector runtime."""

from __future__ import annotations


class ConnectorError(Exception):
    """Base class for connector-runtime failures."""


class RetryableCallError(ConnectorError):
    """Transient failure that may succeed on retry."""


class NonRetryableCallError(ConnectorError):
    """Failure that must not be retried."""


class CallTimeoutError(RetryableCallError):
    """Call exceeded configured timeout budget."""


class CircuitBreakerOpenError(ConnectorError):
    """Circuit breaker blocked the call due to upstream instability."""
