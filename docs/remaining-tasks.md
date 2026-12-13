# Remaining Project Tasks

The local application foundation is complete through Task 120. The following
tasks remain for the full application project. These are intentionally separate
from deployment and require external platform access or production decisions.

## Pending tasks

1. Finalize the production tool catalog and confirm each tool's ownership, permissions, and failure behavior.
2. Connect the approved model provider in a controlled environment and validate real tool-call responses.
3. Configure a Meta developer app for WhatsApp Business Cloud API.
4. Configure Instagram Messaging API access and verify the Instagram webhook.
5. Configure LinkedIn OAuth and validate approved post-sharing capabilities.
6. Add secure secret-store integration for platform credentials and key rotation.
7. Complete live webhook registration, signature verification, and delivery tests for WhatsApp and Instagram.
8. Add persistent conversation storage with retention, deletion, and privacy controls.
9. Add production-grade queueing and retry handling for slow or failed channel responses.
10. Add production monitoring, alerting, dashboards, and log-redaction verification.
11. Run a security review covering dependencies, webhook abuse, authorization, privacy, and platform policies.
12. Run an end-to-end test set using approved sandbox accounts and synthetic user data.
13. Choose and document the hosting architecture, scaling limits, domain, TLS, and health-check strategy.
14. Create deployment automation and environment-specific configuration without committing secrets.
15. Perform a staged deployment, rollback test, and post-deployment smoke test.
16. Decide whether any additional LinkedIn messaging capability is officially available; keep it disabled otherwise.
17. Publish a reviewed release with version, changelog, artifact, operating runbook, and support process.

## Explicitly out of scope

- Scraping or browser automation for WhatsApp, Instagram, or LinkedIn.
- LinkedIn personal-message automation without explicit official access.
- Production deployment until the deployment task is deliberately started.
