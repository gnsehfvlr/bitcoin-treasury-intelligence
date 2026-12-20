# Verification record

Verified on 2026-12-21. The public [GitHub Actions run 50668408220](https://github.com/gnsehfvlr/bitcoin-treasury-intelligence/actions/runs/50668408220) completed successfully at commit `6572ec1cd250762d70fa478f8c3127dfa22b928d`. The later [run 50669157562](https://github.com/gnsehfvlr/bitcoin-treasury-intelligence/actions/runs/50669157562) also passed after the API rate-limit and source-date fixes. Backend, frontend, Playwright, Docker build, and secret-scan jobs passed. These runs are durable logs for CI commands; neither establishes that the Compose stack was started.

| Check | Command or job | Observed result |
| --- | --- | --- |
| Backend deterministic tests | `PYTHONPATH=backend python -m pytest backend/tests -m 'not live' -q` | 19 passed, 4 deselected locally and in run 50669157562 |
| Live source integration tests | `PYTHONPATH=backend python -m pytest backend/tests/test_live.py -q` | 3 passed, 1 skipped locally; SEC Company Facts needs a real operator User-Agent and reachable SEC endpoint |
| Frontend unit tests | `cd frontend && npm run test` | 2 passed locally and in CI |
| Browser E2E | `cd frontend && npx playwright test` with both servers running | 8 passed locally after partial-failure checks; 6 passed in the first CI run |
| Backend lint | `python -m ruff check backend` | Passed locally and in CI |
| Frontend lint and type check | `npm run lint && npm run typecheck` | Passed locally and in CI |
| Frontend production build | `npm run build` | Passed locally and in CI |
| Backend dependency audit | `python -m pip_audit -r backend/requirements.txt` | No known vulnerabilities in CI |
| Frontend dependency audit | `npm audit --audit-level=high` | No vulnerabilities locally or in CI |
| Secret scanning | `gitleaks/gitleaks-action@v2` | Passed in CI |
| Docker images | `docker compose build` | Passed in CI |
| Docker runtime | `docker compose up --build` | Not run; Docker unavailable on the development host |

The local browser session used the four sourced company profiles and a live BTC/USD observation. Ten actual UI screenshots were saved in `docs/screenshots/`; desktop and mobile layouts were inspected. The mainnet UTXO adapter was compared against two independent explorers on a **non-company** address. These checks do not validate company wallet attribution or company transaction flows.

The [financial validation log](validation.md) lists the original disclosures, reconciled figures, reporting dates, unresolved data gaps, and the checks still required for a production release. No `v1.0.0` tag or release has been published.
