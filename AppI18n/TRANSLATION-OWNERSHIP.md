# Translation Ownership

This document defines the first-pass ownership boundaries for split translation bundles.

## Bundles

- `AppStack`: shared platform text (`app`, `common`, `actions`, `navigation`, `sidebar`)
- `AppSpec`: specification/dev-forum text (`devForum.*`)
- `TPLK-App`: all remaining product/domain keys

## Rules

- Product-specific keys must not be stored in `AppStack` or `AppSpec`.
- `AppSpec` is intentionally narrow in first pass: only `devForum.*`.
- If a key must be shared across products, move it to one of the shared top-level groups in `AppStack`.

## CI Guard Baseline

Use `check_translation_ownership.py` in each repo CI:

- AppStack bundle: forbid `devForum`, `patients`, `donors`, `colloquiums`, `coordinations`.
- AppSpec bundle: forbid domain/product keys (`patients`, `donors`, `colloquiums`, `coordinations`).
