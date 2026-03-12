# AppI18n

Shared i18n tooling for the multi-repo AppSpace setup.

## Scope

- Owns translation split/check scripts and ownership conventions.
- Does not own product runtime text bundles directly.

## First-pass scripts

- `scripts/split_translations.py`: splits a monolithic translation JSON into base, AppSpec, and TPL bundles.
- `scripts/check_translation_ownership.py`: fails when a bundle contains forbidden key prefixes.
