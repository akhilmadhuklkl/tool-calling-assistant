# Multi-Channel AI Assistant

[![CI](https://github.com/akhilmadhuklkl/tool-calling-assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/akhilmadhuklkl/tool-calling-assistant/actions/workflows/ci.yml)

An AI assistant foundation for WhatsApp, Instagram, and officially supported LinkedIn capabilities. The project receives channel messages, normalizes them, selects validated tools when needed, generates a response, and sends it back through the originating channel.

See the [documentation hub](docs/README.md) for setup, architecture, API, CI, and workflow guides.

Released under the [MIT License](LICENSE).

Citation metadata is available in [CITATION.cff](CITATION.cff).

The CI workflow is described in [docs/ci.md](docs/ci.md).


## Current scope

- WhatsApp Business Cloud API webhook boundary and text-message flow
- Instagram Messaging API webhook boundary and text-message flow
- LinkedIn OAuth and explicitly confirmed post sharing
- Bounded conversation history
- Tool selection and argument validation
- Retry, timeout, rate-limit, authorization, and duplicate-event protection
- Structured logging, latency measurement, and cost tracking
- Local health and readiness endpoints

Deployment is intentionally deferred.

Security issues should be reported privately according to [SECURITY.md](SECURITY.md).
Contributors are expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
Development workflow details are available in [CONTRIBUTING.md](CONTRIBUTING.md).

GitHub Actions validates the environment template, checks dependencies, scans tracked and pending changes for common API-key and private-key patterns, runs Ruff, runs the full pytest suite, and enforces at least 85% application coverage across Python 3.11–3.14 on pushes to `main` and on pull requests. The workflow can also be started manually from the Actions tab. Pip dependencies are cached using `requirements.txt` as the cache key.

Dependabot checks Python dependencies weekly and GitHub Actions dependencies monthly, opening reviewable update pull requests.

## Architecture

```text
WhatsApp / Instagram / LinkedIn
              ↓
       Webhook or OAuth boundary
              ↓
       Message normalization
              ↓
       Security and deduplication
              ↓
       Assistant backend
              ↓
       Model and tool selection
              ↓
       Validation and execution
              ↓
       Platform-specific response client
```

See [docs/architecture.md](docs/architecture.md) for more detail.

See [CHANGELOG.md](CHANGELOG.md) for the current implementation milestones and deferred work.

## Local setup

Create and activate the virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Create a local environment file from the template:

```powershell
Copy-Item .env.example .env
```

Never commit `.env` or real credentials. The `.gitignore` file excludes them.

Run the local security scan before committing:

```powershell
.\scripts\run_security_scan.ps1
```

## Run locally

Start the development server:

```powershell
.\scripts\run_dev.ps1
```

Open the connected frontend at `http://127.0.0.1:8002/ui/`. The same FastAPI
process serves the Mission Control UI and backend API; no separate npm or
Streamlit process is required.

Health check:

```text
GET http://127.0.0.1:8002/health
```

Readiness check:

```text
GET http://127.0.0.1:8002/ready
```

## Configure Gemini

The active model provider is Google Gemini. Create a key in Google AI Studio
and add it to your local `.env` file; never commit the key:

```env
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.5-flash
```

The application uses Gemini through the `GEMINI_API_KEY` setting. Legacy
OpenAI gateway classes remain isolated for compatibility tests but are not used
by the default application.

## Local tools

The default Gemini tool loop currently exposes three safe local capabilities:

- `document_search` searches approved Markdown project documents.
- `task_management` creates, lists, and completes tasks in the current process session.
- `github_project` supports read-only `repository_status` for the local Git checkout.

GitHub issue actions and social-platform messaging remain unavailable until their
external credentials and handlers are configured. The executor validates every
tool name and argument schema before any handler runs.

When complete channel credentials are present, the application automatically
attaches the WhatsApp and Instagram webhook processors and the approved
LinkedIn sharing client. Missing credentials leave those services disabled
without preventing the local Mission Control UI from starting.

## Run tests

```powershell
.\scripts\run_tests.ps1
```

GitHub Actions runs the same Ruff, security, and pytest checks automatically for pushes to
`main` and pull requests targeting `main`. The badge above shows the latest CI
status.

## Platform boundaries

WhatsApp and Instagram use official Meta APIs and webhook signatures. LinkedIn uses approved OAuth and sharing capabilities. LinkedIn personal-message automation is disabled unless the required official access is granted. Scraping and browser automation are not part of this project.

## Project status

The project is under active local development. Core message models, platform boundaries, assistant orchestration, tool validation, security controls, observability, and local test infrastructure are implemented. External credentials and production deployment remain intentionally out of scope for the current phase.
