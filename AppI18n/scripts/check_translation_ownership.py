#!/usr/bin/env python3
"""Validate translation ownership boundaries for AppSpace repos."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def _flatten_paths(node: Any, prefix: str = "") -> list[str]:
    if not isinstance(node, dict):
        return []

    keys: list[str] = []
    is_leaf = "text" in node or "label" in node
    if is_leaf and prefix:
        keys.append(prefix)
    for key, value in node.items():
        if key in {"text", "label"}:
            continue
        next_prefix = f"{prefix}.{key}" if prefix else key
        keys.extend(_flatten_paths(value, next_prefix))
    return keys


def _load(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"{path} is not a JSON object")
    return value


def _has_forbidden_prefix(key: str, prefixes: list[str]) -> str | None:
    for prefix in prefixes:
        if key == prefix or key.startswith(f"{prefix}."):
            return prefix
    return None


def validate(path: Path, forbidden_prefixes: list[str]) -> list[str]:
    payload = _load(path)
    keys = _flatten_paths(payload)
    violations: list[str] = []
    for key in keys:
        match = _has_forbidden_prefix(key, forbidden_prefixes)
        if match:
            violations.append(f"{key} (forbidden by prefix '{match}')")
    return violations


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check translation key ownership rules.")
    parser.add_argument("--file", required=True, type=Path, help="Bundle to validate.")
    parser.add_argument(
        "--forbid-prefix",
        action="append",
        default=[],
        help="Forbidden top-level or dotted key prefix (repeatable).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    violations = validate(args.file, args.forbid_prefix)
    if violations:
        print(f"Ownership check failed for {args.file}:")
        for violation in violations:
            print(f" - {violation}")
        sys.exit(1)
    print(f"Ownership check passed: {args.file}")


if __name__ == "__main__":
    main()
