# JobBoard.co.zw

Botswana-focused vacancy discovery and aggregation platform operated by Cypher Technologies.

## Product
- Discover publicly available Botswana vacancies from permitted sources.
- Preserve source attribution and link candidates to original adverts and application channels.
- Extract structured vacancy data, deduplicate cross-posts and flag expired or suspicious listings.
- Provide a searchable public portal and authenticated review console.

## Layout
- backend/: FastAPI API and collection services.
- frontend/: React + Vite public portal and admin UI.
- docs/: architecture and source governance.
- infra/: isolated Oracle VPS deployment and Nginx configuration.

## Production domains
- Public portal: https://jobboard.co.zw
- API: https://api.jobboard.co.zw
- Admin console: https://jobboard.co.zw/#/admin\n- Private Vacancy Radar: https://jobboard.co.zw/#/intel

## Local development
1. Copy .env.example to .env and set strong secrets.
2. Start infrastructure with docker compose up -d db redis.
3. Install dependencies with pip install -r backend/requirements.txt.
4. Run API with uvicorn app.main:app --app-dir backend --reload.
5. Run the frontend from frontend/ with npm install && npm run dev.

## Botswana source discovery
See [docs/source-catalog.md](docs/source-catalog.md) for the initial official-employer and recruitment-platform source catalogue, access status and onboarding checklist. Candidate sources remain disabled until their access permissions are verified.

## Source policy
Use official APIs, authorised feeds, public pages whose terms permit automated access, or direct employer submissions. Do not bypass authentication, CAPTCHAs, paywalls, rate limits or platform access controls. Unverified adverts must never be represented as verified.

## Current functional collection path
The first implemented connector is RSS/Atom over HTTPS. Its permission basis must be recorded before an administrator enables it. The scheduled worker fetches approved feeds, keeps source provenance, filters for Botswana-related opportunities, performs deterministic first-pass extraction, deduplicates and sends new vacancies to the human review queue. Nothing is published automatically.

## API deployment
Set VITE_API_BASE_URL=https://api.jobboard.co.zw at frontend build time. Configure CORS_ORIGINS=https://jobboard.co.zw on the API. Run Alembic migrations, create the initial admin with python -m scripts.create_admin, then run the API, Celery worker and Celery Beat services.

## Deployment status
The application foundation is implemented on the feature branch and has passed its current CI checks. Production deployment, DNS records, TLS certificates, and real vacancy-source activation remain separate operational steps. No changes are made to existing VPS services by this repository setup.
\n\n## Private Vacancy Radar\n\nSee [docs/private-vacancy-radar.md](docs/private-vacancy-radar.md) for the private discovery profile, indexed search connector, server-side API key setup and rollout instructions. The radar is authenticated and does not expose a public vacancy-submission form.\n