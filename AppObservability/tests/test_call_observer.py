from __future__ import annotations

import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from call_observer import create_call_attempt_observer


class CallObserverTests(unittest.TestCase):
    def test_metric_sink_receives_standard_fields(self) -> None:
        seen: list[tuple[str, float, dict[str, str]]] = []

        def sink(name: str, value: float, labels: dict[str, str]) -> None:
            seen.append((name, value, labels))

        observer = create_call_attempt_observer(metric_sink=sink)
        observer(
            endpoint="/patients/1",
            correlation_id="abc",
            attempt=1,
            duration_ms=12.5,
            result="success",
            error_class=None,
        )

        self.assertEqual(len(seen), 1)
        name, value, labels = seen[0]
        self.assertEqual(name, "connector.call.attempt.duration_ms")
        self.assertEqual(value, 12.5)
        self.assertEqual(labels["result"], "success")
        self.assertEqual(labels["error_class"], "none")


if __name__ == "__main__":
    unittest.main()
