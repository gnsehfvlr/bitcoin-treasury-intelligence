# Contributing

Issues and pull requests are welcome. For a new company, link to an official filing or investor relations disclosure that explicitly states a BTC balance, its as-of date, and the reporting entity. Record announcement date separately from the acquisition period. Do not infer company-wide acquisition cost from partial purchases or attribute a wallet from a third-party label alone.

Run `python -m pytest backend/tests -m "not live"`, `python -m ruff check backend`, `npm run lint`, `npm run typecheck`, and `npm run build` before a pull request. Live tests require network access and may be skipped in deterministic CI.
