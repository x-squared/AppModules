from __future__ import annotations

import sys
import time
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from call_policy import CallPolicy
from circuit_breaker import CircuitBreaker, CircuitBreakerConfig
from errors import NonRetryableCallError, RetryableCallError
from request_context import RequestContext
from sync_gateway import execute


class SyncGatewayTests(unittest.TestCase):
    def test_retries_then_success(self) -> None:
        attempts = {"count": 0}

        def flaky(_: float) -> str:
            attempts["count"] += 1
            if attempts["count"] < 3:
                raise RetryableCallError("temporary")
            return "ok"

        result = execute(
            endpoint="/x",
            call_fn=flaky,
            policy=CallPolicy(timeout_ms=1000, max_attempts=3, base_backoff_ms=1, max_backoff_ms=2),
        )
        self.assertEqual(result, "ok")
        self.assertEqual(attempts["count"], 3)

    def test_non_retryable_stops_immediately(self) -> None:
        attempts = {"count": 0}

        def broken(_: float) -> str:
            attempts["count"] += 1
            raise NonRetryableCallError("bad request")

        with self.assertRaises(NonRetryableCallError):
            execute(
                endpoint="/x",
                call_fn=broken,
                policy=CallPolicy(timeout_ms=1000, max_attempts=5),
            )
        self.assertEqual(attempts["count"], 1)

    def test_deadline_prevents_late_attempt(self) -> None:
        context = RequestContext.create(timeout_ms=1)
        time.sleep(0.01)

        with self.assertRaises(RetryableCallError):
            execute(
                endpoint="/x",
                call_fn=lambda _: "never",
                policy=CallPolicy(timeout_ms=1000, max_attempts=1),
                context=context,
            )

    def test_circuit_breaker_opens_after_failures(self) -> None:
        breaker = CircuitBreaker(CircuitBreakerConfig(failure_threshold=2, reset_timeout_ms=1000))

        def fail(_: float) -> str:
            raise RetryableCallError("temporary")

        for _ in range(2):
            with self.assertRaises(RetryableCallError):
                execute(
                    endpoint="/x",
                    call_fn=fail,
                    policy=CallPolicy(timeout_ms=100, max_attempts=1),
                    circuit_breaker=breaker,
                )
        self.assertEqual(breaker.state, "open")


if __name__ == "__main__":
    unittest.main()
