from __future__ import annotations

import json
from pathlib import Path
from threading import Lock
from typing import Any
from datetime import datetime, timezone


class FileBackedMockOperationStore:
    """Generic file-backed operation store for interactive mock flows."""

    def __init__(self, *, store_path: str | None = None) -> None:
        self._lock = Lock()
        self._store_path = Path(store_path).expanduser() if store_path else None
        self._ops_by_id: dict[str, dict[str, Any]] = {}
        self._op_id_by_key: dict[str, str] = {}
        with self._lock:
            self._reload_from_disk_locked()

    def _reload_from_disk_locked(self) -> None:
        if not self._store_path or not self._store_path.exists():
            return
        try:
            raw = json.loads(self._store_path.read_text(encoding="utf-8"))
        except Exception:
            return
        ops = raw.get("ops_by_id")
        keys = raw.get("op_id_by_key")
        if isinstance(ops, dict):
            self._ops_by_id = ops
        if isinstance(keys, dict):
            self._op_id_by_key = keys

    def _save_to_disk_locked(self) -> None:
        if not self._store_path:
            return
        self._store_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = self._store_path.with_suffix(self._store_path.suffix + ".tmp")
        payload = {
            "ops_by_id": self._ops_by_id,
            "op_id_by_key": self._op_id_by_key,
        }
        tmp_path.write_text(json.dumps(payload, ensure_ascii=True), encoding="utf-8")
        tmp_path.replace(self._store_path)

    @staticmethod
    def _utc_now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    def _delete_operation_locked(self, *, operation_id: str) -> bool:
        if operation_id not in self._ops_by_id:
            return False
        del self._ops_by_id[operation_id]
        stale_keys = [key for key, mapped_id in self._op_id_by_key.items() if mapped_id == operation_id]
        for key in stale_keys:
            del self._op_id_by_key[key]
        return True

    def create_or_get_pending(
        self,
        *,
        key: str,
        operation_id: str,
        operation_type: str,
        schema: dict,
        sample_payload: dict | list,
        form_url: str,
    ) -> dict[str, Any]:
        with self._lock:
            self._reload_from_disk_locked()
            existing_id = self._op_id_by_key.get(key)
            if existing_id is None:
                existing_id = operation_id
                self._op_id_by_key[key] = existing_id
                self._ops_by_id[existing_id] = {
                    "status": "pending",
                    "operation_type": operation_type,
                    "payload": None,
                    "status_code": None,
                    "error_code": None,
                    "error_detail": None,
                    "schema": schema,
                    "sample_payload": sample_payload,
                    "form_url": form_url,
                    "created_at": self._utc_now_iso(),
                    "updated_at": self._utc_now_iso(),
                }
                self._save_to_disk_locked()
            elif existing_id not in self._ops_by_id:
                self._ops_by_id[existing_id] = {
                    "status": "pending",
                    "operation_type": operation_type,
                    "payload": None,
                    "status_code": None,
                    "error_code": None,
                    "error_detail": None,
                    "schema": schema,
                    "sample_payload": sample_payload,
                    "form_url": form_url,
                    "created_at": self._utc_now_iso(),
                    "updated_at": self._utc_now_iso(),
                }
                self._save_to_disk_locked()
            op = self._ops_by_id[existing_id]
            op["form_url"] = form_url
            # Keep schema/sample aligned with current caller-provided contract
            # so UI improvements are visible without requiring a new operation key.
            op["schema"] = schema
            op["sample_payload"] = sample_payload
            op["updated_at"] = self._utc_now_iso()
            return {
                "operation_id": existing_id,
                "status": op["status"],
                "operation_type": op["operation_type"],
                "payload": op.get("payload"),
                "status_code": op.get("status_code"),
                "error_code": op.get("error_code"),
                "error_detail": op.get("error_detail"),
                "schema": op.get("schema"),
                "sample_payload": op.get("sample_payload"),
                "form_url": op.get("form_url"),
                "created_at": op.get("created_at"),
                "updated_at": op.get("updated_at"),
            }

    def complete(self, *, operation_id: str, payload: dict | list) -> bool:
        with self._lock:
            self._reload_from_disk_locked()
            op = self._ops_by_id.get(operation_id)
            if not op or op.get("status") != "pending":
                return False
            op["payload"] = payload
            op["status"] = "ready"
            op["updated_at"] = self._utc_now_iso()
            self._save_to_disk_locked()
            return True

    def fail(self, *, operation_id: str, status_code: int, error_code: str, detail: str) -> bool:
        with self._lock:
            self._reload_from_disk_locked()
            op = self._ops_by_id.get(operation_id)
            if not op or op.get("status") != "pending":
                return False
            op["status"] = "errored"
            op["status_code"] = status_code
            op["error_code"] = error_code
            op["error_detail"] = detail
            op["updated_at"] = self._utc_now_iso()
            self._save_to_disk_locked()
            return True

    def cancel(self, *, operation_id: str) -> bool:
        with self._lock:
            self._reload_from_disk_locked()
            op = self._ops_by_id.get(operation_id)
            if not op or op.get("status") != "pending":
                return False
            op["status"] = "cancelled"
            op["status_code"] = 409
            op["error_code"] = "MOCK_CANCELLED"
            op["error_detail"] = "Mock operation was cancelled by user."
            op["updated_at"] = self._utc_now_iso()
            self._save_to_disk_locked()
            return True

    def get(self, *, operation_id: str) -> dict[str, Any] | None:
        with self._lock:
            self._reload_from_disk_locked()
            op = self._ops_by_id.get(operation_id)
            if not op:
                return None
            return {
                "operation_id": operation_id,
                "status": op["status"],
                "operation_type": op["operation_type"],
                "payload": op.get("payload"),
                "status_code": op.get("status_code"),
                "error_code": op.get("error_code"),
                "error_detail": op.get("error_detail"),
                "schema": op.get("schema"),
                "sample_payload": op.get("sample_payload"),
                "form_url": op.get("form_url"),
                "can_cancel": op["status"] == "pending",
                "has_payload": op.get("payload") is not None,
                "created_at": op.get("created_at"),
                "updated_at": op.get("updated_at"),
            }

    def list(self) -> list[dict[str, Any]]:
        with self._lock:
            self._reload_from_disk_locked()
            operations: list[dict[str, Any]] = []
            for operation_id, op in self._ops_by_id.items():
                operations.append(
                    {
                        "operation_id": operation_id,
                        "status": op["status"],
                        "operation_type": op["operation_type"],
                        "form_url": op.get("form_url"),
                        "can_cancel": op["status"] == "pending",
                        "has_payload": op.get("payload") is not None,
                        "status_code": op.get("status_code"),
                        "error_code": op.get("error_code"),
                        "error_detail": op.get("error_detail"),
                        "created_at": op.get("created_at"),
                        "updated_at": op.get("updated_at"),
                    }
                )
            operations.sort(
                key=lambda item: (
                    str(item.get("updated_at") or ""),
                    str(item.get("created_at") or ""),
                    str(item.get("operation_id") or ""),
                ),
                reverse=True,
            )
            return operations

    def delete(self, *, operation_id: str) -> bool:
        with self._lock:
            self._reload_from_disk_locked()
            deleted = self._delete_operation_locked(operation_id=operation_id)
            if deleted:
                self._save_to_disk_locked()
            return deleted

    def clear_closed(self) -> int:
        with self._lock:
            self._reload_from_disk_locked()
            closed_ids = [
                operation_id
                for operation_id, op in self._ops_by_id.items()
                if op.get("status") != "pending"
            ]
            for operation_id in closed_ids:
                self._delete_operation_locked(operation_id=operation_id)
            if closed_ids:
                self._save_to_disk_locked()
            return len(closed_ids)
