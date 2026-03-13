from __future__ import annotations

import sys
import tempfile
import time
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from mock_operation_store import FileBackedMockOperationStore


class MockOperationStoreTests(unittest.TestCase):
    def test_create_complete_and_reload(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            store_path = f"{tmpdir}/ops.json"
            store = FileBackedMockOperationStore(store_path=store_path)
            created = store.create_or_get_pending(
                key="patient|p1||",
                operation_id="op1",
                operation_type="patient",
                schema={"type": "object"},
                sample_payload={"id": "p1"},
                form_url="http://localhost/form/op1",
            )
            self.assertEqual(created["status"], "pending")
            self.assertTrue(store.complete(operation_id="op1", payload={"id": "p1"}))

            reloaded = FileBackedMockOperationStore(store_path=store_path)
            op = reloaded.get(operation_id="op1")
            self.assertIsNotNone(op)
            assert op is not None
            self.assertEqual(op["status"], "ready")
            self.assertEqual(op["payload"], {"id": "p1"})
            self.assertTrue(op["has_payload"])
            self.assertIsNotNone(op["updated_at"])

    def test_cancel_pending_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            store = FileBackedMockOperationStore(store_path=f"{tmpdir}/ops.json")
            store.create_or_get_pending(
                key="patient|p2||",
                operation_id="op2",
                operation_type="patient",
                schema={},
                sample_payload={},
                form_url="http://localhost/form/op2",
            )
            self.assertTrue(store.cancel(operation_id="op2"))
            op = store.get(operation_id="op2")
            assert op is not None
            self.assertEqual(op["status"], "cancelled")
            self.assertFalse(store.cancel(operation_id="op2"))

    def test_complete_and_fail_require_pending_status(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            store = FileBackedMockOperationStore(store_path=f"{tmpdir}/ops.json")
            store.create_or_get_pending(
                key="patient|p3||",
                operation_id="op3",
                operation_type="patient",
                schema={},
                sample_payload={},
                form_url="http://localhost/form/op3",
            )
            self.assertTrue(store.cancel(operation_id="op3"))
            self.assertFalse(store.complete(operation_id="op3", payload={"id": "p3"}))
            self.assertFalse(
                store.fail(
                    operation_id="op3",
                    status_code=500,
                    error_code="X",
                    detail="not allowed",
                )
            )

    def test_list_sorts_latest_first(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            store = FileBackedMockOperationStore(store_path=f"{tmpdir}/ops.json")
            store.create_or_get_pending(
                key="patient|old||",
                operation_id="op-old",
                operation_type="patient",
                schema={},
                sample_payload={},
                form_url="http://localhost/form/op-old",
            )
            time.sleep(0.001)
            store.create_or_get_pending(
                key="patient|new||",
                operation_id="op-new",
                operation_type="patient",
                schema={},
                sample_payload={},
                form_url="http://localhost/form/op-new",
            )
            operations = store.list()
            self.assertGreaterEqual(len(operations), 2)
            self.assertEqual(operations[0]["operation_id"], "op-new")

    def test_delete_and_clear_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            store = FileBackedMockOperationStore(store_path=f"{tmpdir}/ops.json")
            store.create_or_get_pending(
                key="patient|keep||",
                operation_id="op-keep",
                operation_type="patient",
                schema={},
                sample_payload={},
                form_url="http://localhost/form/op-keep",
            )
            store.create_or_get_pending(
                key="patient|done||",
                operation_id="op-done",
                operation_type="patient",
                schema={},
                sample_payload={},
                form_url="http://localhost/form/op-done",
            )
            self.assertTrue(store.complete(operation_id="op-done", payload={"id": "done"}))
            self.assertTrue(store.delete(operation_id="op-done"))
            self.assertIsNone(store.get(operation_id="op-done"))
            # Recreate one closed and one pending, then clear closed.
            store.create_or_get_pending(
                key="patient|closed||",
                operation_id="op-closed",
                operation_type="patient",
                schema={},
                sample_payload={},
                form_url="http://localhost/form/op-closed",
            )
            self.assertTrue(store.cancel(operation_id="op-closed"))
            cleared = store.clear_closed()
            self.assertGreaterEqual(cleared, 1)
            remaining_ids = [item["operation_id"] for item in store.list()]
            self.assertIn("op-keep", remaining_ids)
            self.assertNotIn("op-closed", remaining_ids)


if __name__ == "__main__":
    unittest.main()
