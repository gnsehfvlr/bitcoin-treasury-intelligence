# Deployment notes

`docker compose up --build` runs PostgreSQL, FastAPI, and Next.js. The backend creates its current schema and imports the four curated evidence records on startup. The local frontend is at `http://localhost:3000`; OpenAPI is at `http://localhost:8000/docs`.

For public deployment, provide a real `SEC_USER_AGENT`, change `POSTGRES_PASSWORD`, terminate TLS at a reverse proxy, restrict database networking, apply request rate limiting, and schedule `pg_dump` backups. Capture service logs and alert on failed BTC price refreshes and stale disclosures. Do not publish a market cap or mNAV without an equity data license and timestamp matching.

The Docker images and Compose startup passed in a [clean GitHub Actions Linux runner](https://github.com/gnsehfvlr/bitcoin-treasury-intelligence/actions/runs/50670486271). CI checked PostgreSQL readiness, the API health endpoint, the web page, and the four-company total. Docker is unavailable on the Windows development host. Production deployment, backup restoration, schema migrations, and high availability remain unverified.
