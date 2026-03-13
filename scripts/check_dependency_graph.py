#!/usr/bin/env python3
"""Basic AppSpace dependency-graph hygiene checks for AppModules.

This script intentionally keeps scope small and deterministic:
- fail on legacy repo token usage from the pre-rename era in this repository
- fail on cyclic edges in declared high-level dependency graph
"""

from __future__ import annotations

from pathlib import Path


TEXT_EXTENSIONS = {".py", ".sh", ".md", ".qmd", ".yml", ".yaml", ".json"}
SKIP_DIRS = {".git", ".venv", "node_modules", "__pycache__"}
SCAN_ROOTS = ("AppDocs", "AppI18n", "AppApiFoundation", "AppConnectors", "AppObservability", "scripts")
LEGACY_REPO_TOKEN = "TPL" + "-App"

# Consumer -> provider edges (high-level ownership intent).
DEPENDENCY_EDGES: dict[str, set[str]] = {
    "AppModules": set(),
    "AppStack": {"AppModules"},
    "AppSpec": {"AppStack", "AppModules"},
    "TPLK-App": {"AppStack", "AppSpec", "AppModules"},
    "My-RPA": {"AppStack", "AppSpec", "AppModules"},
    "Chess-App": {"AppStack", "AppSpec", "AppModules"},
}


def _iter_text_files(repo_root: Path):
    for root_name in SCAN_ROOTS:
        base = repo_root / root_name
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            if any(part in SKIP_DIRS for part in path.parts):
                continue
            if path.suffix.lower() not in TEXT_EXTENSIONS:
                continue
            yield path


def _scan_legacy_repo_tokens(repo_root: Path) -> list[str]:
    violations: list[str] = []
    for path in _iter_text_files(repo_root):
        text = path.read_text(encoding="utf-8", errors="ignore")
        if LEGACY_REPO_TOKEN in text:
            rel = path.relative_to(repo_root)
            violations.append(str(rel))
    return violations


def _check_cycle(edges: dict[str, set[str]]) -> list[str]:
    visiting: set[str] = set()
    visited: set[str] = set()
    parent: dict[str, str | None] = {}

    def visit(node: str) -> list[str] | None:
        visiting.add(node)
        for nxt in edges.get(node, set()):
            if nxt in visited:
                continue
            if nxt in visiting:
                # Reconstruct cycle path.
                cycle = [nxt]
                cur = node
                while cur != nxt and cur in parent:
                    cycle.append(cur)
                    cur = parent[cur] or nxt
                cycle.append(nxt)
                cycle.reverse()
                return cycle
            parent[nxt] = node
            found = visit(nxt)
            if found:
                return found
        visiting.remove(node)
        visited.add(node)
        return None

    for node in edges:
        if node in visited:
            continue
        parent[node] = None
        found = visit(node)
        if found:
            return found
    return []


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]

    violations = _scan_legacy_repo_tokens(repo_root)
    cycle = _check_cycle(DEPENDENCY_EDGES)

    if violations:
        print(f"Legacy repo token `{LEGACY_REPO_TOKEN}` found in:")
        for item in violations:
            print(f" - {item}")
        return 1
    if cycle:
        print("Dependency cycle detected:")
        print(" -> ".join(cycle))
        return 1

    print("Dependency graph check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
