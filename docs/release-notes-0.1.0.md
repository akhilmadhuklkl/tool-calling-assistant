# Tool-Calling Assistant 0.1.0

## Included

- Multi-channel text-message processing for WhatsApp and Instagram.
- Approved LinkedIn OAuth and explicitly confirmed text sharing.
- Normalized message models and validated tool arguments.
- Bounded agent execution with safe tool and model failure handling.
- Webhook signature checks, replay protection, rate limiting, and authorization.
- Health, readiness, diagnostics, integration-status, smoke-test, and package-build checks.
- Automated verification across Python 3.11–3.14 with coverage enforcement.

## Deferred

- Production deployment and live platform verification.
- Production secret-store and monitoring configuration.
- Persistent database-backed conversation history.
- Instagram media and non-text message handling.
- LinkedIn personal-message automation without approved access.

## Verification

The release passed the repository security scan, dependency consistency check,
188 automated tests, the API smoke test, and wheel building.
