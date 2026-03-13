#!/usr/bin/env python3
"""Split monolithic translations into ownership bundles.

Output bundles:
- AppStack: shared platform/base keys
- AppSpec:  dev-forum/spec capability keys
- TPLK-App: product/domain specific keys
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


BASE_TOP_LEVEL_KEYS = {
    "app",
    "common",
    "actions",
    "navigation",
    "sidebar",
}

APPSPEC_TOP_LEVEL_KEYS = {
    "devForum",
}


def _sorted_deep(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _sorted_deep(value[k]) for k in sorted(value.keys())}
    if isinstance(value, list):
        return [_sorted_deep(item) for item in value]
    return value


def _load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        content = json.load(handle)
    if not isinstance(content, dict):
        raise ValueError("Expected translation root to be a JSON object.")
    return content


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(_sorted_deep(payload), handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def split_translations(source: Path, out_base: Path, out_appspec: Path, out_tpl: Path) -> None:
    source_payload = _load_json(source)

    base_payload: dict[str, Any] = {}
    appspec_payload: dict[str, Any] = {}
    tpl_payload: dict[str, Any] = {}

    for top_key, top_value in source_payload.items():
        if top_key in BASE_TOP_LEVEL_KEYS:
            base_payload[top_key] = top_value
            continue
        if top_key in APPSPEC_TOP_LEVEL_KEYS:
            appspec_payload[top_key] = top_value
            continue
        tpl_payload[top_key] = top_value

    _write_json(out_base, base_payload)
    _write_json(out_appspec, appspec_payload)
    _write_json(out_tpl, tpl_payload)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Split translation bundles by ownership.")
    parser.add_argument("--source", required=True, type=Path, help="Path to monolithic translations.json")
    parser.add_argument("--out-base", required=True, type=Path, help="Output for shared/base bundle")
    parser.add_argument("--out-appspec", required=True, type=Path, help="Output for AppSpec bundle")
    parser.add_argument("--out-tpl", required=True, type=Path, help="Output for TPL bundle")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    split_translations(
        source=args.source,
        out_base=args.out_base,
        out_appspec=args.out_appspec,
        out_tpl=args.out_tpl,
    )


if __name__ == "__main__":
    main()
