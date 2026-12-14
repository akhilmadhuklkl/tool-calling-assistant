# Changelog

## 0.1.0 - 2026-12-14

### Added

- Multi-channel assistant architecture for WhatsApp, Instagram, and approved LinkedIn capabilities.
- Normalized incoming and outgoing message models.
- Tool schemas and Pydantic argument validation.
- Bounded agent execution with a five-step limit.
- WhatsApp and Instagram webhook boundaries with signature verification.
- WhatsApp and Instagram text-message parsing and response clients.
- LinkedIn OAuth and explicitly confirmed post-sharing support.
- Conversation history, deduplication, rate limiting, and authorization controls.
- Structured logging, latency measurement, and usage/cost tracking.
- Health, readiness, local development, and verification scripts.
- Local webhook fixtures and extensive automated test coverage.
- GitHub Actions CI for Ruff, pytest, API smoke tests, coverage reporting, and Python 3.11–3.14.
- CI safeguards including an 85% coverage floor, job timeout, manual runs, and short-lived artifacts.
- Dependabot updates for Python and GitHub Actions dependencies.
- Security scanning for tracked, staged, and working-tree credential patterns.
- Pull-request, issue, security, contribution, conduct, and licensing documentation.

### Deferred

- Production deployment.
- Real external credentials and live platform verification.
- Instagram media and non-text message handling.
- LinkedIn personal-message automation without approved access.
- Persistent database-backed conversation history.
