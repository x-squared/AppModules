#!/usr/bin/env python3
"""Fail if product manuals are present in AppModules/AppDocs."""

from __future__ import annotations

import sys
from pathlib import Path


APPDOCS_ROOT = Path("AppDocs")
ALLOWED_FILES = {
    Path("README.md"),
    Path("APPDOCS-SCOPE-PLAN.md"),
}
ALLOWED_SUFFIXES = {
    ".md",
}
FORBIDDEN_SUFFIXES = {
    ".qmd",
}
FORBIDDEN_PRODUCT_TOKENS = (
    "tpl",
    "patient",
    "donor",
    "colloq",
    "coordination",
    "recipient",
    "episode",
    "my-rpa",
    "appspec",
)


def is_allowed(path: Path) -> bool:
    rel = path.relative_to(APPDOCS_ROOT)
    if rel in ALLOWED_FILES:
        return True
    if rel.suffix.lower() in ALLOWED_SUFFIXES:
        return True
    return False


def has_forbidden_product_token(path: Path) -> bool:
    lower_name = path.name.lower()
    return any(token in lower_name for token in FORBIDDEN_PRODUCT_TOKENS)


def main() -> int:
    if not APPDOCS_ROOT.exists():
        print(f"Missing {APPDOCS_ROOT}")
        return 1

    violations: list[str] = []
    for entry in APPDOCS_ROOT.rglob("*"):
        if entry.is_dir():
            continue
        rel = entry.relative_to(APPDOCS_ROOT)
        suffix = entry.suffix.lower()
        if suffix in FORBIDDEN_SUFFIXES:
            violations.append(f"{rel} (forbidden suffix '{suffix}' in shared docs module)")
            continue
        if rel.parts and rel.parts[0] == "adr" and has_forbidden_product_token(entry):
            violations.append(f"{rel} (product-specific ADR filename token)")
            continue
        if is_allowed(entry):
            continue
        violations.append(f"{rel} (not in AppDocs allowlist)")

    if violations:
        print("AppDocs scope check failed. Unexpected files:")
        for item in violations:
            print(f" - {item}")
        return 1

    print("AppDocs scope check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
