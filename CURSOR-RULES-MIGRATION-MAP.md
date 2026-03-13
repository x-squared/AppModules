## Cursor Rules Migration Map

Legacy source: `TPL-App/.cursor/rules` (37 rules)

Migration status: second pass complete, all mapped rules migrated.

### Final distribution

- `TPLK-App/.cursor/rules/`: 37 rules (full legacy set migrated)
- `AppSpec/.cursor/rules/`: 16 rules (architecture/spec/backend-quality subset)
- `AppStack/.cursor/rules/`: 9 rules (foundation/backend-quality subset)
- `AppModules/.cursor/rules/`: 7 rules (cross-repo governance subset + native rules)

### Notes

- Migration is intentional by bounded-context ownership, not uniform mirroring.
- `AppModules` is the governance home for cross-repo boundary/dependency policy.
- Repo-local rule sets are now the active source of truth for Cursor behavior in AppSpace.
