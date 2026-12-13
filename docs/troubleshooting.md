# Troubleshooting

## Dependencies are missing

Activate the project virtual environment and install the declared dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Environment validation fails

Run `./scripts/validate_env.ps1` and compare `.env` with `.env.example`.
Never add real credentials to the repository. The local webhook flows are
designed to run without external credentials when using the test configuration.

## The smoke test cannot import `app`

Run it through the provided wrapper, which sets the project root on
`PYTHONPATH`:

```powershell
./scripts/run_smoke_test.ps1
```

## The package build fails

Install the development dependencies and run:

```powershell
./scripts/build_package.ps1
```

The script uses the local build environment. If the wheel output is stale, the
script clears `dist/` before building again.

## Tests fail after a change

Run the complete verification command to see formatting, security, and test
failures together:

```powershell
./scripts/run_verify.ps1
```
