# Verification record

Verified on 2026-12-21. The public [GitHub Actions run 50670697933](https://github.com/gnsehfvlr/bitcoin-treasury-intelligence/actions/runs/50670697933) passed at commit `92e35d4977813de0e6550c5e100cb59929f92995`. Backend, frontend, Playwright, Docker Compose startup and service checks, dependency audits, and secret scanning all passed. The run is the durable log for CI commands. Production deployment was not tested.

| Check | Command or job | Observed result |
| --- | --- | --- |
| Backend deterministic tests | `PYTHONPATH=backend python -m pytest backend/tests -m 'not live' -q` | 20 passed, 4 deselected locally and in CI |
| Live source integration tests | `PYTHONPATH=backend python -m pytest backend/tests/test_live.py -q` | 3 passed, 1 skipped locally; SEC Company Facts needs a real operator User-Agent and reachable SEC endpoint |
| Frontend unit tests | `cd frontend && npm run test` | 2 passed locally and in CI |
| Browser E2E | `cd frontend && npx playwright test` with both servers running | 8 passed locally and in CI |
| Backend lint | `python -m ruff check backend` | Passed locally and in CI |
| Frontend lint and type check | `npm run lint && npm run typecheck` | Passed locally and in CI |
| Frontend production build | `npm run build` | Passed locally and in CI |
| Backend dependency audit | `python -m pip_audit -r backend/requirements.txt` | No known vulnerabilities in CI |
| Frontend dependency audit | `npm audit --audit-level=high` | No vulnerabilities locally or in CI |
| Secret scanning | `gitleaks/gitleaks-action@v2` | Passed in CI |
| Docker images | `docker compose build` | Passed in CI |
| Docker runtime | `cp .env.example .env`, `docker compose up -d --build`, and API/web/database checks | Passed in run 50670697933 on a clean Linux runner |

The local browser session used the four sourced company profiles and a live BTC/USD observation. Ten actual UI screenshots were saved in `docs/screenshots/`; desktop and mobile layouts were inspected. The mainnet UTXO adapter was compared against two independent explorers on a **non-company** address. These checks do not validate company wallet attribution or company transaction flows.

The [financial validation log](validation.md) lists the original disclosures, reconciled figures, reporting dates, unresolved data gaps, and the checks still required for a production release. No `v1.0.0` tag or release has been published.
