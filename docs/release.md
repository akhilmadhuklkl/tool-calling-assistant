# Release Readiness

Deployment is intentionally deferred, but the repository can be prepared for
a future release with the following sequence:

1. Update the version in `pyproject.toml` and the changelog.
2. Run `./scripts/run_verify.ps1`.
3. Run `./scripts/run_smoke_test.ps1`.
4. Run `./scripts/build_package.ps1` and inspect the wheel in `dist/`.
5. Review dependency, security, and documentation changes.
6. Create a reviewed Git tag and release notes.

The GitHub Actions workflow already validates tests, coverage, smoke behavior,
and wheel creation. It does not publish packages, deploy services, or use live
platform credentials.

Before any production release, add an explicit deployment plan, secret-store
configuration, platform verification, rollback procedure, and monitoring
checks.
