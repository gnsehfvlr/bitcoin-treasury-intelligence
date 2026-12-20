# Architecture

```mermaid
flowchart LR
  A[Official company disclosures] --> B[Curated evidence records]
  S[SEC Company Facts, optional] --> C[Bounded collectors]
  M[Mempool.space price and UTXO API] --> C
  B --> D[(PostgreSQL or SQLite)]
  C --> D
  D --> E[Decimal analytics and scenario engine]
  D --> G[Evidence graph projection]
  E --> F[FastAPI read-only API]
  G --> F
  F --> U[Next.js UI and reports]
```

The database stores company identities, source evidence, dated holdings and financial snapshots, treasury events, BTC spot observations, and attributed wallets. `known_at` is separate from `as_of` to prevent retrospective disclosures from masquerading as contemporaneously known data. Repeated seed imports use unique keys and do not duplicate events. Numeric storage uses SQL `NUMERIC`; analytics use Python `Decimal`.

The graph is a database projection rather than a separate Neo4j service. Each relationship carries an evidence URL and confidence level. This keeps local setup small while preserving graph semantics. The browser uses Cytoscape to explore the API response.

`backend/app/collectors.py` allows only fixed HTTPS source hosts, rejects redirects, caps documents at 5 MB, times out, and retries temporary failures. Arbitrary URLs cannot enter this fetch path. SEC collection requires an operator-supplied User-Agent with a real contact email. The API remains usable when external sources fail; the last stored BTC price remains available with its observation time.

The current automatic loop refreshes BTC/USD every 15 minutes. The MARA filing verification and SEC Company Facts probe are operator-run through `python -m app.refresh`. A general filing discovery scheduler, capital structure collector, corporate wallet catalog, and alert delivery system remain future work.

For production, run behind a TLS reverse proxy with request limits, scheduled database backups, monitoring, and a licensed equity market data feed. PostgreSQL is the Compose default; SQLite is the manual local default. Migrations are not yet managed by Alembic, so schema changes need an explicit migration before production upgrades.
