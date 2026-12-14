# Testing

## Full verification

Run the project verification wrapper before committing:

```powershell
./scripts/run_verify.ps1
```

It validates the environment template, runs the repository security scan,
checks installed dependency consistency, checks formatting, runs Ruff, executes
the complete test suite, runs the API smoke test, and builds the wheel.

## Focused test commands

Run all tests directly:

```powershell
python -m pytest -q
```

Run a specific test file or test name:

```powershell
python -m pytest -q tests/test_api.py
python -m pytest -q -k webhook
```

## Coverage

Generate a terminal coverage report and XML report locally:

```powershell
python -m pytest -q --cov=app --cov-report=term-missing --cov-report=xml:coverage.xml
```

CI requires at least 85% total application coverage.

## API smoke test

The in-process smoke test checks health, readiness, diagnostics, safe
integration status, unsigned-webhook rejection for WhatsApp and Instagram,
unsupported LinkedIn webhooks, and LinkedIn validation, consent, and missing-
configuration responses without external credentials:

```powershell
./scripts/run_smoke_test.ps1
```

The verification wrapper runs this smoke test and builds the wheel
automatically, and CI also executes both checks in every matrix job. Use
`run_smoke_test.ps1` directly when you only need the fast API-boundary check.
