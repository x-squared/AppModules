# AppObservability

Scope: shared observability utilities for technical runtime behavior.

## Connector call telemetry

- `src/call_observer.py` provides a standard call-attempt observer callback.
- Standard fields:
  - `correlation_id`
  - `endpoint`
  - `attempt`
  - `duration_ms`
  - `result`
  - `error_class`
- Supports logging and optional metric sink wiring.
