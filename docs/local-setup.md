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

This runs Git whitespace validation, Ruff, and the complete pytest suite in one command.
