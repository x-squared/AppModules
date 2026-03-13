"""Observability helpers for connector call attempts."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import logging


@dataclass(frozen=True)
class CallAttemptEvent:
    endpoint: str
    correlation_id: str
    attempt: int
    duration_ms: float
    result: str
    error_class: str | None


MetricSink = Callable[[str, float, dict[str, str]], None]


def create_call_attempt_observer(
    *,
    logger: logging.Logger | None = None,
    metric_sink: MetricSink | None = None,
) -> Callable[..., None]:
    """Create standard observer callback for connector runtime attempts."""

    log = logger or logging.getLogger("appmodules.connectors")

    def _observer(
        *,
        endpoint: str,
        correlation_id: str,
        attempt: int,
        duration_ms: float,
        result: str,
        error_class: str | None,
    ) -> None:
        event = CallAttemptEvent(
            endpoint=endpoint,
            correlation_id=correlation_id,
            attempt=attempt,
            duration_ms=duration_ms,
            result=result,
            error_class=error_class,
        )
        log.info(
            "connector_call_attempt endpoint=%s correlation_id=%s attempt=%s duration_ms=%.2f result=%s error_class=%s",
            event.endpoint,
            event.correlation_id,
            event.attempt,
            event.duration_ms,
            event.result,
            event.error_class or "-",
        )
        if metric_sink is not None:
            metric_sink(
                "connector.call.attempt.duration_ms",
                event.duration_ms,
                {
                    "endpoint": event.endpoint,
                    "result": event.result,
                    "error_class": event.error_class or "none",
                },
            )

    return _observer
