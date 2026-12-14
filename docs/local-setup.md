# Local Setup

The project has its own local directory and isolated Python virtual environment. It is intentionally separate from the other AI projects in the workspace.

## Start the development server

From PowerShell, run:

```powershell
.\scripts\run_dev.ps1
```

The default local address is `http://127.0.0.1:8000`. To use another port:

```powershell
.\scripts\run_dev.ps1 -Port 8010
```

The server uses Uvicorn reload mode for local development only.

## Run tests

From PowerShell, run:

```powershell
.\scripts\run_tests.ps1
```

The script runs the complete pytest suite using the project virtual environment.

## Run quality checks

```powershell
.\scripts\run_quality.ps1
```

This runs Ruff lint checks followed by the complete pytest suite.

## Verify before committing

```powershell
.\scripts\run_verify.ps1
```

This runs environment-template validation, the security scan, dependency
consistency checks, Git whitespace validation, Ruff, the complete pytest suite,
the API smoke test, and a wheel build in one command.

The standalone security-scan command remains available when you only need the
credential-pattern check.

## Run the security scan

```powershell
.\scripts\run_security_scan.ps1
```

This checks that real `.env` files are not tracked and scans tracked source files for common credential patterns.

## Run the API smoke test

```powershell
.\scripts\run_smoke_test.ps1
```

This checks the local health, diagnostics, and unsigned-webhook rejection paths without contacting external services.

## Validate environment setup

```powershell
.\scripts\validate_env.ps1
```

This validates the environment template and detects unchanged placeholders in a local `.env` file without printing secret values.

## Configure channel request timeouts

Set `CHANNEL_HTTP_TIMEOUT_SECONDS` in `.env` to control how long WhatsApp,
Instagram, and LinkedIn outbound requests may wait. The accepted range is
greater than 0 and at most 60 seconds; the default is 10 seconds.

Set `MODEL_HTTP_TIMEOUT_SECONDS` to control how long model-provider requests
may wait. The accepted range is greater than 0 and at most 120 seconds; the
default is 30 seconds.

Set `MODEL_MAX_RETRIES` to control SDK retries for transient model-provider
failures. It accepts 0–5 retries and defaults to 2.

Set `MODEL_MAX_RESPONSE_CHARS` to limit generated response length. It accepts
100–100,000 characters and defaults to 10,000.

Set `TOOL_MAX_RESULT_CHARS` to limit the serialized size of a tool result before
it is returned to the model loop. It accepts 100–1,000,000 characters and
defaults to 20,000.

Set `CONVERSATION_MAX_TURNS` and `CONVERSATION_MAX_CHARS` to control the amount
of recent conversation retained for model context. They default to 20 turns and
40,000 characters; the configured values are bounded to prevent unbounded
memory and context growth.

Set `WEBHOOK_MAX_BODY_BYTES` to limit incoming WhatsApp and Instagram request
body size. It accepts 1,024–10,000,000 bytes and defaults to 1,000,000 bytes.
