# Security Controls

## Webhook authenticity

WhatsApp and Instagram webhook requests are validated with the Meta
`X-Hub-Signature-256` HMAC header. Unsigned or incorrectly signed requests are
rejected before message processing.

## Authorization and abuse controls

- Sender authorization is checked against the configured allowlist.
- Repeated event identifiers are rejected through deduplication.
- Per-sender rate limits protect the assistant from bursts of requests.
- Tool arguments are validated with Pydantic before execution.
- Normalized message identifiers are bounded to 512 characters.
- Agent execution is bounded by a maximum step count and tool timeout.

## Secrets

Credentials belong in local environment configuration or the hosting
platform’s secret store. They must not be committed, included in logs, or
copied into issue reports. The repository security scan checks tracked and
pending changes for common credential patterns.

Tool failures are returned with safe generic messages. Structured logs retain
tool names, event types, attempts, and timing, but omit raw connection errors
and exception traces that could contain sensitive provider details.

## Scope boundaries

Deployment, live platform credentials, and production secret management remain
intentionally deferred. LinkedIn personal-message automation is disabled unless
the required official access is granted.
