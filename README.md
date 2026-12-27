# Cypher Jobs Intelligence

Botswana-focused vacancy discovery and aggregation platform by Cypher Technologies.

## Product
- Discover publicly available Botswana vacancies from permitted sources.
- Preserve source attribution and link candidates to original adverts and application channels.
- Extract structured vacancy data, deduplicate cross-posts and flag expired or suspicious listings.
- Provide a searchable public portal and authenticated review console.

## Layout
- backend/: FastAPI API and collection services.
- frontend/: React + Vite public portal and admin UI.
- docs/: architecture and source governance.

## Local development
1. Copy .env.example to .env and set strong secrets.
2. Start infrastructure with docker compose up -d db redis.
3. Install dependencies with pip install -r backend/requirements.txt.
4. Run API with uvicorn app.main:app --app-dir backend --reload.
5. Run the frontend from frontend/ with npm install && npm run dev.

## Source policy
Use official APIs, authorised feeds, public pages whose terms permit automated access, or direct employer submissions. Do not bypass authentication, CAPTCHAs, paywalls, rate limits or platform access controls. Unverified adverts must never be represented as verified.

## Current milestone
Foundation scaffold: architecture, API health endpoint, container configuration and frontend shell. Database migrations, authentication, connectors, AI extraction and moderation follow.


## Admin console
After the API is deployed and the first admin account is created, open the frontend at `/#/admin`. The admin UI stores its short-lived bearer token in session storage only.

## Current functional collection path
The first enabled connector is RSS/Atom over HTTPS. Its permission basis must be recorded before an administrator enables it. The scheduled worker fetches approved feeds, keeps source provenance, filters for Botswana-related opportunities, performs deterministic first-pass extraction, deduplicates and sends new vacancies to the human review queue. Nothing is published automatically.

## API deployment
Set `VITE_API_BASE_URL` at frontend build time to the public API origin. Configure `CORS_ORIGINS` on the API to the exact frontend origin. Run Alembic migrations, create the initial admin with `python -m scripts.create_admin`, then run the API, Celery worker and Celery Beat services.
