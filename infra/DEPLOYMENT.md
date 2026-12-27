# JobBoard.co.zw production deployment

## Topology
- Product: JobBoard.co.zw, operated by Cypher Technologies.
- Frontend: GitHub Pages at https://jobboard.co.zw
- API: Oracle VPS behind Nginx at https://api.jobboard.co.zw
- Host port: 127.0.0.1:8010 (kept separate from existing services already using port 8000)
- Compose services: API, Celery worker, Celery Beat, PostgreSQL 16 and Redis 7.

## VPS paths
Use a dedicated deployment directory such as /opt/jobboard. Do not share volumes or databases with other applications.

## DNS and TLS
- In the repository Settings → Pages, set the custom domain to jobboard.co.zw. This repository publishes with a custom GitHub Actions workflow; GitHub documents that a CNAME file is ignored for this publishing method, so the Settings value is essential.
- At the DNS provider, point the apex (@) to GitHub Pages with four A records: 185.199.108.153, 185.199.109.153, 185.199.110.153 and 185.199.111.153. Optionally add the four GitHub Pages IPv6 AAAA records from the official GitHub documentation.
- Optionally add www as a CNAME to tarieciphertech.github.io if you want GitHub's apex/www redirect behaviour.
- Create an A record for api.jobboard.co.zw pointing to the existing Oracle VPS public IP 129.151.191.134. Keep the DNS record DNS-only (no proxy) while validating the Nginx origin and TLS; do not overwrite unrelated records.
- Do not change nameservers or existing MX/TXT records unrelated to JobBoard.
- Wait for DNS propagation, verify the records, then enable Enforce HTTPS in repository Settings → Pages when GitHub makes it available.
- Provision the API certificate after the API hostname resolves to the VPS. Start with an HTTP-only Nginx virtual host, obtain the certificate with Certbot (for example, certbot --nginx -d api.jobboard.co.zw), then install the supplied TLS-enabled config and reload Nginx.

## Backend deployment
1. Create /opt/jobboard and clone the repository.
2. Copy .env.example to .env and set unique secrets. Use a random JWT_SECRET of at least 32 characters and a unique database password. Do not commit .env.
3. Set CORS_ORIGINS=https://jobboard.co.zw.
4. Build and start database/Redis: docker compose up -d db redis.
5. Build the app: docker compose build.
6. Run migrations: docker compose run --rm api alembic -c alembic.ini upgrade head.
7. Create the first administrator: docker compose run --rm api python -m scripts.create_admin.
8. Start all services: docker compose up -d.
9. Verify /health/live and /health/ready before routing traffic.

## Frontend deployment
Enable GitHub Pages with GitHub Actions in repository settings. Set the repository Actions variable VITE_API_BASE_URL to https://api.jobboard.co.zw. Merge the approved implementation to main to trigger the Pages deployment. The admin console is available at https://jobboard.co.zw/#/admin.

## Operations
- PostgreSQL and Redis must remain private; only the API is bound to loopback.
- Back up PostgreSQL daily to encrypted off-host storage and test restoration.
- Monitor disk usage, worker failures, source freshness and API readiness.
- Keep each source disabled until its automated-access permission basis is reviewed.
- Never run broad social-network scraping or bypass access controls. Add social connectors only via approved official APIs/partner access.
