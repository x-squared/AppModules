# AppApiFoundation

Scope: shared, business-agnostic API foundation artifacts used by business repos.

## Ownership intent

- This module owns reusable API basics (contracts, transport-level conventions, technical error mapping patterns).
- Business repos (for example `TPLK-App`) keep domain-specific enumerations and mapping logic.
- If logic is generic and reusable across multiple business repos, move it here first.

## Runtime primitives

- `src/mock_operation_store.py`: reusable file-backed operation state store for interactive mock flows
  (`pending`, `ready`, `errored`, `cancelled`) with list/get/complete/fail/cancel APIs.
- Business repos provide concrete service-specific keys, schemas, sample payloads, and trigger routes.

## Boundary rule

- Do not place business value universes (for example patient/contact domain code lists) in this module.
- Keep domain code keys and labels in owning business repositories.

## Non-goals

- No business workflow orchestration.
- No project-specific persistence model rules.
