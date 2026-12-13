# Continuous Integration

The GitHub Actions workflow in `.github/workflows/ci.yml` runs on pushes to
`main`, pull requests targeting `main`, and manual workflow dispatches.

Each matrix job runs on Python 3.11, 3.12, 3.13, and 3.14 and performs these
checks:

1. Install the project dependencies and verify dependency consistency.
2. Validate the environment template.
3. Run Ruff and the security scan.
4. Run the test suite with an 85% minimum application-coverage requirement.
5. Run the in-process API smoke test.
6. Build a wheel from `pyproject.toml`.

Pytest XML results, coverage XML, and the built wheel are uploaded as artifacts
for 14 days. The job has a 10-minute timeout, and stale runs are cancelled when
a newer run for the same ref starts.

To reproduce the main checks locally:

```powershell
./scripts/run_verify.ps1
./scripts/run_smoke_test.ps1
./scripts/build_package.ps1
```
