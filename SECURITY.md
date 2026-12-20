# Security policy

Please report vulnerabilities privately through GitHub's security advisory feature for this repository. Do not post exploit details in public issues.

The service is read-only. It never requests wallet keys, seed phrases, signatures, or custody permissions. External fetches use fixed HTTPS hosts, a 5 MB response cap, timeouts, and retry limits. The public API exposes no arbitrary URL fetcher or database write endpoint. The application has a 120-request-per-minute, per-client, per-process rate limit; a multi-instance deployment also needs a shared limit at a reverse proxy. Deploy behind a reverse proxy with TLS and database backups. Restrict database access to the backend network. Set a real SEC contact User-Agent before enabling SEC collection.

Never commit `.env` or credentials. Rotate a secret immediately if exposed.
