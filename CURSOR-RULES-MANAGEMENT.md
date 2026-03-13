## Cursor Rules Management

This workspace now manages rules per repository in each repo-local `.cursor/rules/` directory.

### Active rule homes

- `TPLK-App/.cursor/rules/`: product/domain and implementation rules for the main app.
- `AppSpec/.cursor/rules/`: spec-focused backend and model/spec sync rules.
- `AppStack/.cursor/rules/`: foundational architecture rules for stack-level backend scaffolding.
- `AppModules/.cursor/rules/`: cross-repo governance and dependency/boundary rules.

### Source and migration approach

- Legacy source was `TPL-App/.cursor/rules/`.
- Migration is selective by bounded-context ownership, not blind copy of all legacy rules.
- Rules that are app-domain specific should live only in the owning repo.
- Rules that encode cross-repo policy should live in `AppModules`.

### Operational guidance

- Add or change a rule in the repo where the rule should apply.
- If a rule should apply to multiple repos, copy it intentionally and keep wording aligned.
- When introducing new repos, seed `.cursor/rules/` from the closest existing bounded context, then trim.
