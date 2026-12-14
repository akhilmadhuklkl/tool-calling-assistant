# Observability

## Structured logs

The application emits structured events for request handling, tool execution,
failures, and model interactions. Logs should contain correlation and timing
information needed to debug a request, but never credentials or raw sensitive
payloads.

## Measurements

The service records:

- Request and tool-call latency.
- Tool success and failure outcomes.
- Model usage and estimated cost.
- Agent step counts and bounded-loop failures.

These measurements support the project’s interview metrics: tool-selection
accuracy, argument validity, steps per task, latency, and cost per task.

## Health endpoints

- `GET /health` confirms the process is responding.
- `GET /ready` reports whether the application is ready to accept work.
- `GET /diagnostics` returns safe runtime metadata without secrets.
- `GET /integration-status` reports which configured integrations have the
  required non-blank credentials without returning secret values.

`/health` is a liveness-style process check and remains successful even when
credentials are absent. `/ready` returns HTTP 503 and identifies missing model
credentials when the assistant cannot accept work. Readiness and integration
status treat empty or whitespace-only credentials as missing, matching the
validation performed by the channel clients. The API smoke test checks these
boundaries locally and in CI.
