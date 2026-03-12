# AppDatabase

Shared database operations module.

## Scope
- connection/session bootstrap
- db admin/data orchestration helpers
- seed framework primitives
- backup/export/import support assets

## Boundary
- app-specific domain models/migrations/seeds remain in each app repository
- AppDatabase provides platform-level DB operations and reusable tooling only
