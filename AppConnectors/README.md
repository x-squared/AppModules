# AppConnectors

Scope: shared connector/runtime building blocks for synchronous upstream calls.

## Ownership intent

- Owns technical call scaffolding: timeout budgets, retries, circuit-breaker behavior, request context propagation.
- Must remain domain-agnostic. No business DTO mapping, no patient/condition domain rules.

## Runtime primitives

- `src/call_policy.py`
- `src/request_context.py`
- `src/errors.py`
- `src/circuit_breaker.py`
- `src/sync_gateway.py`
