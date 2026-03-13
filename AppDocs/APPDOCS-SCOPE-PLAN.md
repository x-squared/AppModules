# AppDocs Scope Reduction Plan

This module currently still contains copied product manuals from `TPLK-App`.

## Target state

- `AppModules/AppDocs` contains only shared doc tooling/templates/conventions.
- Product manuals live only in product repos:
  - `TPLK-App/doc`
  - `AppSpec/doc`
  - `My-RPA/doc` (when introduced)

## Execution steps

1. Keep shared files in `AppDocs` (template packs, lint scripts, CI helpers).
2. Remove product-manual copies from `AppDocs`.
3. Update each product repo CI to build/check its own `doc/`.
4. Add a guard in `AppDocs` CI that fails if product-domain manual content is introduced again.

## Guard status

- `scripts/check_appdocs_scope.sh` blocks:
  - `.qmd` manuals in `AppDocs`
  - non-allowlisted files in `AppDocs`
  - product-domain tokens in `AppDocs/adr/*` filenames
