# Deployment notes

`docker compose up --build` runs PostgreSQL, FastAPI, and Next.js. The backend creates its current schema and imports the four curated evidence records on startup. The local frontend is at `http://localhost:3000`; OpenAPI is at `http://localhost:8000/docs`.

For public deployment, provide a real `SEC_USER_AGENT`, change `POSTGRES_PASSWORD`, terminate TLS at a reverse proxy, restrict database networking, apply request rate limiting, and schedule `pg_dump` backups. Capture service logs and alert on failed BTC price refreshes and stale disclosures. Do not publish a market cap or mNAV without an equity data license and timestamp matching.

The current Docker configuration has not been executed in this Windows environment because Docker is unavailable. Verify it on a Docker host before using it in production. Schema migrations and high availability are not implemented.
