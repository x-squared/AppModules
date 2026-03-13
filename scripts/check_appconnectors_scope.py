#!/usr/bin/env python3
"""Guard AppConnectors against business-domain drift."""

from __future__ import annotations

from pathlib import Path
import re

BUSINESS_TOKEN_PATTERN = re.compile(
    r"\b(patient|patients|condition|conditions|donor|donors|episode|episodes|colloqium|colloquium|coordination|procurement)\b",
    flags=re.IGNORECASE,
)


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    source_root = repo_root / "AppConnectors" / "src"
    violations: list[str] = []

    for path in source_root.rglob("*.py"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        match = BUSINESS_TOKEN_PATTERN.search(text)
        if match:
            rel = path.relative_to(repo_root)
            violations.append(f"{rel} -> '{match.group(0)}'")

    if violations:
        print("Business-domain token found in AppConnectors scope:")
        for item in violations:
            print(f" - {item}")
        return 1

    print("AppConnectors scope check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
