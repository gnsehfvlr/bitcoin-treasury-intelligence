<p align="center"><img src="docs/logo.svg" alt="Bitcoin Treasury Intelligence logo" width="76"></p>

![Bitcoin Treasury Intelligence banner](docs/banner.svg)

# Bitcoin Treasury Intelligence

**Follow the Bitcoin. Understand the Corporations.**

[![MIT License](https://img.shields.io/badge/license-MIT-f7931a)](LICENSE) [![CI](https://github.com/gnsehfvlr/bitcoin-treasury-intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/gnsehfvlr/bitcoin-treasury-intelligence/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/Python-3.12-3776ab) ![Next.js](https://img.shields.io/badge/Next.js-16-111820)

Bitcoin Treasury Intelligence is an open-source research platform for corporate Bitcoin holdings, disclosures, valuation and evidence relationships. The current repository is a **four-company research preview**. It has a real database and live BTC price feed, but it is not yet a comprehensive global treasury dataset or a production-grade investment data service.

## Why this project?

BTC rankings alone hide reporting dates, purchase periods, cost-basis gaps and funding context. This project keeps the original disclosure next to the number, calculates financial metrics only from available inputs, and exposes the difference between what a company reports and what a public blockchain address might show. Every unavailable value is N/A.

## Real UI screenshots

Captured with Playwright from the running Next.js application and FastAPI backend, using company-disclosed BTC snapshots and Mempool.space BTC/USD. Screens intentionally show N/A and empty states where evidence is absent.

| Dashboard | Company Explorer |
| --- | --- |
| ![Global treasury dashboard](docs/screenshots/overview.png) | ![Company explorer](docs/screenshots/companies.png) |
| Company intelligence | Disclosed holdings history |
| ![Tesla company dashboard](docs/screenshots/company.png) | ![Strategy holdings history](docs/screenshots/history.png) |
| Comparison | Wallet attribution status |
| ![Company comparison](docs/screenshots/comparison.png) | ![Wallet intelligence](docs/screenshots/wallets.png) |
| Evidence graph | Scenario simulator |
| ![Knowledge graph](docs/screenshots/graph.png) | ![Scenario simulator](docs/screenshots/simulator.png) |
| Report preview | Mobile layout |
| ![Financial report preview](docs/screenshots/report.png) | ![Mobile dashboard](docs/screenshots/mobile.png) |

## What works now

- Four sourced holdings profiles: Strategy, MARA, Metaplanet and Tesla. The latest disclosed snapshots span **2026-09-30 to 2026-12-13**.
- Dated holdings history for Strategy and MARA; four disclosed treasury events with acquisition periods and announcement dates kept separate.
- Live BTC/USD refresh every 15 minutes from Mempool.space, with observation timestamp and stale fallback in the database.
- Decimal valuation, cost basis where actually disclosed, unrealized P&L, BTC per share, and scenario calculations.
- Database-backed evidence graph with source URLs and an interactive Cytoscape explorer.
- Company search, filters, comparison, activity timeline, wallet attribution status, methodology and HTML/PDF/CSV/JSON exports.
- Read-only FastAPI API, SQLite local mode, PostgreSQL Compose configuration, bounded source collectors, retry logic, and deterministic plus live tests.
- A stale BTC-price marker, partial-data fallbacks when the activity or graph endpoint fails, and a per-process API request limit.

### Dashboard and company intelligence

The dashboard sums each company's latest **disclosed** BTC snapshot. As-of dates differ, so the displayed 943,021 BTC is a **tracked-sample total**, not the current worldwide corporate BTC balance. Company pages show the individual as-of date, the primary source and the BTC price observation time. Full-portfolio USD cost is available for Strategy and Tesla among the current records.

### Financial analytics

The engine uses Python `Decimal`, not binary floating point, for all calculations. It distinguishes common shares from diluted shares and keeps missing inputs unknown. Equity mNAV and EV mNAV are defined, implemented and tested, but the current UI shows **N/A** because a licensed, timestamp-aligned equity market data feed is not configured. Historical mNAV and BTC yield require dated market and share series and are not yet available. See [methodology](docs/methodology.md).

### Wallet intelligence and graph

The mainnet UTXO adapter can calculate confirmed address balances. It was cross-checked against Blockstream on a public non-company address. **Zero company wallets are attributed**: no address was added without evidence of company ownership or control. The graph visualizes verified company, BTC, country and disclosure-event relationships; it does not invent wallet flows.

### Scenario simulator

Choose a BTC price, additional purchase amount, debt, shares, cash and assumed mNAV. The calculator shows BTC value, P&L, a treasury NAV estimate and an illustrative share price where inputs suffice. Additional BTC is assumed purchased at the scenario price for its cost basis. These outputs are user assumptions, not forecasts.

## Architecture and data pipeline

```mermaid
flowchart LR
  A[Official disclosures] --> B[Evidence and dated snapshots]
  M[Mempool.space price] --> C[Validated collectors]
  S[SEC Company Facts optional] --> C
  B --> D[(PostgreSQL / SQLite)]
  C --> D
  D --> E[Decimal analytics]
  D --> G[Evidence graph projection]
  E --> F[FastAPI]
  G --> F
  F --> U[Next.js dashboard and exports]
```

The relational database also stores graph evidence. This avoids requiring Neo4j for a small local installation. Source data, computation and presentation are separate modules. [Architecture detail](docs/architecture.md).

## Technology

Next.js 16, React 19, TypeScript, Apache ECharts, Cytoscape.js, FastAPI, SQLAlchemy, Pydantic, PostgreSQL or SQLite, Pytest, Vitest and Playwright. Docker Compose is provided for local orchestration.

## Quick start

### Docker

```bash
git clone https://github.com/gnsehfvlr/bitcoin-treasury-intelligence.git
cd bitcoin-treasury-intelligence
cp .env.example .env
docker compose up --build
```

Open `http://localhost:3000` and `http://localhost:8000/docs`. GitHub Actions [built and started the Compose stack](https://github.com/gnsehfvlr/bitcoin-treasury-intelligence/actions/runs/50670486271) on a clean Linux runner, then checked PostgreSQL, the API, the web page, and the sourced company total. The Windows development host had no Docker installation. See [deployment notes](docs/deployment.md).

### Manual installation (verified with Python 3.12 and Node 22)

In terminal 1:

```bash
python -m venv .venv
# Activate .venv using your shell's activation command.
python -m pip install -r backend/requirements.txt
PYTHONPATH=backend python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In terminal 2:

```bash
cd frontend
npm ci
npm run dev
```

On Windows PowerShell, set `$env:PYTHONPATH='backend'` before running Uvicorn. `npm run dev` uses port 3000 unless occupied. For a manually hosted frontend on another port, add its origin to `CORS_ORIGINS`.

### Environment variables

| Variable | Purpose | Default |
| --- | --- | --- |
| `DATABASE_URL` | SQLAlchemy database URL | `sqlite:///./treasury.db` |
| `CORS_ORIGINS` | Comma-separated frontend origins | Local development ports |
| `SEC_USER_AGENT` | Real operator contact required for SEC requests | Unset |
| `NEXT_PUBLIC_API_URL` | Browser API base URL, set at build time | `http://localhost:8000` |
| `POSTGRES_PASSWORD` | Compose database password | Local-only example |

Do not commit `.env`. `SEC_USER_AGENT` is blank by default; set a real operator contact before SEC collection.

## Usage and API

```bash
curl http://localhost:8000/api/overview
curl http://localhost:8000/api/companies/TSLA
curl http://localhost:8000/api/graph
curl 'http://localhost:8000/api/companies/TSLA/report?format=pdf' -o tesla.pdf
curl -X POST http://localhost:8000/api/scenario -H 'Content-Type: application/json' \
  -d '{"ticker":"TSLA","price_usd":"50000","cash_usd":"20000000","debt_usd":"10000000"}'
```

OpenAPI documentation is served at `/docs`; the schema is at `/openapi.json`. `python -m app.refresh` rechecks the MARA filing, refreshes BTC/USD and probes SEC Company Facts if `SEC_USER_AGENT` is set. It does not discover new filings automatically.

## Sources and validation

Primary evidence includes [Strategy's ledger](https://www.strategy.com/ledger), [MARA's 10-Q](https://ir.mara.com/sec-filings/all-sec-filings/content/0001507605-26-000028/mara-20260930.htm), a [Metaplanet disclosure](https://metaplanet.jp/disclosure-pdf/140120261005546274.pdf), and [Tesla's 10-Q](https://ir.tesla.com/_flysystem/s3/sec/000162828026066775/tsla-20260930-gen.pdf). BTC spot data is from [Mempool.space](https://mempool.space/docs/api/rest). [Source terms and selection](docs/data-sources.md) explain why Yahoo, CoinGecko, SEDAR+ and EDINET data are not republished.

Four companies have source-linked BTC quantities; MARA's value was re-parsed from its live 10-Q. The requested ten-company financial reconciliation remains incomplete. Equity mNAV, capital structure, corporate wallet attribution and on-chain corporate flow validation are pending. The detailed [validation log](docs/validation.md) records what was checked and what was not.

## Tests

```bash
PYTHONPATH=backend python -m pytest backend/tests -m 'not live' -q
PYTHONPATH=backend python -m pytest backend/tests/test_live.py -q
python -m ruff check backend
cd frontend
npm run lint
npm run typecheck
npm run test
npm run build
npm audit --audit-level=high
E2E_BASE_URL=http://localhost:3000 npx playwright test
```

The browser tests require both servers running and a Playwright Chromium installation (`npx playwright install chromium`). Live tests require external network access; the SEC test additionally requires a real contact User-Agent. The GitHub Actions workflow runs deterministic backend tests, frontend checks, Playwright, Docker Compose startup, dependency audit and secret scanning. The [latest verified code run passed](https://github.com/gnsehfvlr/bitcoin-treasury-intelligence/actions/runs/50670697933). See the [verification record](docs/verification.md) for exact test counts and remaining checks.

## Known limitations and roadmap

This preview does **not** implement automated global company discovery, a licensed stock price feed, historical mNAV, full capital structure analysis, verified corporate wallet monitoring, AI-generated narrative, alert delivery, an RSS feed, general revision ingestion, or ten-company validation. The rule-based company notes are the only intelligence summaries. The database schema has no migration manager yet. A clean-runner Compose startup passed in CI; production deployment and operations checks remain unverified.

Next milestones are: (1) a compliant equity data source and time-aligned market cap history, (2) at least ten primary-source company reconciliations, (3) official wallet evidence and multi-explorer validation, (4) filing discovery and amendment-aware ingestion, (5) alert delivery, database migrations and production operations checks. A `v1.0.0` release should follow these gates, not precede them.

## Security, contributing and license

The app is read-only and never asks for keys, seed phrases or transaction signatures. External fetches are fixed-host, size-limited and timed out. See [security policy](SECURITY.md) and [contributing guide](CONTRIBUTING.md). Licensed under [MIT](LICENSE).

**Disclaimer:** Informational software only. Figures can be stale, incomplete or incomparable across dates and accounting policies. Nothing here is investment advice.
