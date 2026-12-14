# Deployment Plan

Deployment is intentionally deferred until live platform credentials and an
approved hosting environment are available.

## Required preparation

1. Choose a managed Python hosting environment that supports FastAPI and HTTPS.
2. Configure production environment variables through the platform secret
   store; never copy `.env` files or credentials into the image or repository.
3. Configure HTTPS webhook URLs for WhatsApp and Instagram and register the
   required verification tokens and signing secrets with the official platform
   applications.
4. Configure the approved LinkedIn OAuth redirect URI and store client
   credentials in the secret store.
5. Run `./scripts/run_verify.ps1` against the release commit before promotion.

## Promotion checks

- Confirm `/health` responds successfully.
- Confirm `/ready` reports readiness with the intended model credentials.
- Confirm `/integration-status` reports only expected configured integrations.
- Send signed test webhooks and verify normalized responses.
- Verify logs contain no credentials or raw sensitive payloads.

## Rollback and monitoring

- Keep the previous application image or release artifact available for rollback.
- Roll back when health checks fail, webhook signatures cannot be validated, or
  provider errors persist after investigation.
- Monitor request latency, tool failures, model failures, webhook rejection
  rates, agent-step limits, and estimated cost.
- Revoke and rotate exposed credentials immediately and review the security
  scan before restoring traffic.
