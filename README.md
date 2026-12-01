# C6 Universal App Builder

Standalone C6 product for authorised website reconnaissance, public repository inspection and Android wrapper project generation.

## Current status

**MVP scaffold — not a production app factory yet.**

- Flask web interface and JSON API.
- Read-only metadata inspection of public websites.
- Read-only metadata and bounded tree inspection of public GitHub repositories.
- Capacitor Android wrapper project ZIP export with a build receipt.
- Automated security and regression tests.

Not yet implemented: AI-driven site reconstruction, authenticated crawling, private repository access, APK/AAB compilation or signing, iOS builds, store submission, automated deployment, or Mission Control approval/evidence integration.

## Run locally

Python 3.10+ recommended.

```bash
python -m pip install -r requirements.txt
python -m app_builder.app
```

Open http://127.0.0.1:5055.

## API

- `GET /api/health`
- `GET /api/capabilities`
- `POST /api/inspect` — JSON: `{"kind":"website","source":"https://example.com"}`
- `POST /api/inspect` — JSON: `{"kind":"github_repo","source":"owner/repository"}`
- `POST /api/build` — JSON: `{"source_url":"https://example.com","app_name":"Example","package_id":"za.co.example.app"}`; returns a ZIP scaffold.

## Test

```bash
pytest -q
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/ROADMAP.md](docs/ROADMAP.md).

This repository owns the App Builder product. C6Group.AiOS/C6-Os remains the wider C6 governance and capability registry; integration must use explicit authenticated contracts, not a hidden module dependency.

## Security

Website recon accepts public HTTP(S) on standard ports only; local/private/reserved targets are rejected and redirects are not followed. GitHub recon is public-only and never executes repository source. Use only targets you own or are authorised to inspect. Never commit credentials or signing keys.

Generated ZIP status is `SCAFFOLD_ONLY_NOT_BUILT`. APK/AAB creation, device QA, signing and store release are separate gated stages.
