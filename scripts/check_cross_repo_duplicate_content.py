#!/usr/bin/env python3
"""Detect forbidden byte-identical files across selected AppSpace zones.

This check intentionally targets high-signal ownership boundaries first.
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path


RULES = [
    {
        "name": "appdocs-vs-tpl-docs",
        "left": ("AppModules", "AppDocs"),
        "right": ("TPLK-App", "doc"),
        "extensions": {".md", ".qmd"},
    },
    {
        "name": "appdocs-vs-appspec-docs",
        "left": ("AppModules", "AppDocs"),
        "right": ("AppSpec", "doc"),
        "extensions": {".md", ".qmd"},
    },
]


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _collect_files(root: Path, extensions: set[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    if not root.exists():
        return result
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in extensions:
            continue
        result[str(path.relative_to(root))] = _hash_file(path)
    return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check forbidden cross-repo duplicate content.")
    parser.add_argument(
        "--appspace-root",
        type=Path,
        default=Path(".."),
        help="Path to AppSpace root (default: parent of AppModules repo).",
    )
    parser.add_argument(
        "--strict-missing",
        action="store_true",
        help="Fail if one side of a configured rule is missing.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = args.appspace_root.resolve()
    violations: list[str] = []
    skipped: list[str] = []

    for rule in RULES:
        left_root = root.joinpath(*rule["left"])
        right_root = root.joinpath(*rule["right"])
        if not left_root.exists() or not right_root.exists():
            message = f"{rule['name']} (missing path: {left_root} or {right_root})"
            if args.strict_missing:
                violations.append(message)
            else:
                skipped.append(message)
            continue

        left_files = _collect_files(left_root, rule["extensions"])
        right_files = _collect_files(right_root, rule["extensions"])
        if not left_files or not right_files:
            continue

        left_hash_to_paths: dict[str, list[str]] = {}
        for rel_path, digest in left_files.items():
            left_hash_to_paths.setdefault(digest, []).append(rel_path)

        for right_rel, right_digest in right_files.items():
            matching_left = left_hash_to_paths.get(right_digest, [])
            for left_rel in matching_left:
                violations.append(
                    f"{rule['name']}: {left_root / left_rel} == {right_root / right_rel}"
                )

    if skipped:
        print("Duplicate-content check skipped rules:")
        for item in skipped:
            print(f" - {item}")

    if violations:
        print("Forbidden cross-repo duplicate content detected:")
        for item in violations:
            print(f" - {item}")
        return 1

    print("Cross-repo duplicate-content check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
