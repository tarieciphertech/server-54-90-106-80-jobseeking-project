# Cypher Jobs production deployment

## Topology
- Frontend: GitHub Pages at https://jobs.cyphertech.co.zw
- API: Oracle VPS behind Nginx at https://jobs-api.cyphertech.co.zw
- Host port: 127.0.0.1:8010 (kept separate from existing services already using port 8000)
- Compose services: API, Celery worker, Celery Beat, PostgreSQL 16 and Redis 7.

## VPS paths
Use a dedicated deployment directory such as /opt/cypher-jobs. Do not share volumes or databases with other Cypher applications.

## DNS
Create an A record for jobs-api.cyphertech.co.zw to the VPS public IP. Configure jobs.cyphertech.co.zw as the GitHub Pages custom domain in repository settings and create its DNS record as GitHub Pages instructs.

## Backend deployment
1. Create /opt/cypher-jobs and clone the repository.
2. Copy .env.example to .env and set unique secrets. Use a random JWT_SECRET of at least 32 characters and a unique database password. Do not commit .env.
3. Set CORS_ORIGINS=https://jobs.cyphertech.co.zw.
4. Build and start database/Redis: docker compose up -d db redis.
5. Build the app: docker compose build.
6. Run migrations: docker compose run --rm api alembic -c alembic.ini upgrade head.
7. Create the first administrator: docker compose run --rm api python -m scripts.create_admin.
8. Start all services: docker compose up -d.
9. Start with an HTTP-only Nginx virtual host for the API domain, then obtain the certificate with Certbot (for example, `certbot --nginx -d jobs-api.cyphertech.co.zw`). After the certificate exists, install the supplied TLS-enabled config from infra/nginx and reload Nginx.
10. Verify /health/live and /health/ready before routing traffic.

## Frontend deployment
Enable GitHub Pages with GitHub Actions in repository settings. Set the repository Actions variable VITE_API_BASE_URL to https://jobs-api.cyphertech.co.zw. Merge the approved implementation to main to trigger the Pages deployment. The admin console is available at /#/admin.

## Operations
- PostgreSQL and Redis must remain private; only the API is bound to loopback.
- Back up PostgreSQL daily to encrypted off-host storage and test restoration.
- Monitor disk usage, worker failures, source freshness and API readiness.
- Keep each source disabled until its automated-access permission basis is reviewed.
- Never run broad social-network scraping or bypass access controls. Add social connectors only via approved official APIs/partner access.
