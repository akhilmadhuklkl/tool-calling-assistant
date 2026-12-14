# Contributing

## Development setup

1. Create and activate a Python 3.11–3.14 virtual environment.
2. Install dependencies with `python -m pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` only when local configuration is needed.

## Before opening a pull request

Run the complete local verification command:

```powershell
./scripts/run_verify.ps1
```

The verification command also builds the distributable package. To run only
that package check, use:

```powershell
./scripts/build_package.ps1
```

The build script uses the installed development dependencies and does not
download a separate isolated build environment.

This validates the environment template, runs the security scan, checks
formatting, runs Ruff, executes the test suite, runs the API smoke test, and
builds the wheel. Do not include real credentials, personal data, or generated
coverage artifacts in a pull request.

## Changes and reviews

- Use a focused branch and a descriptive commit message.
- Add or update tests for behavior changes.
- Update documentation when setup, API behavior, or security expectations change.
- Keep deployment work deferred unless the task explicitly includes it.
- Use the pull-request checklist and respond to review feedback clearly.

For security concerns, follow [SECURITY.md](SECURITY.md) instead of opening a
public issue.
