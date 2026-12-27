# Backend

## Configuration
Copy the root .env.example to .env. Set a strong unique POSTGRES_PASSWORD, JWT_SECRET (at least 32 characters), BOOTSTRAP_ADMIN_EMAIL and BOOTSTRAP_ADMIN_PASSWORD (at least 14 characters). Never commit .env.

## Database
From the backend directory:
```bash
pip install -r requirements.txt
alembic -c alembic.ini upgrade head
```

## Create first administrator
From the backend directory after migrations:
```bash
python -m scripts.create_admin
```
The script refuses to overwrite an existing account.

## Run API
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Routes
- POST /api/v1/auth/login
- GET /api/v1/jobs
- GET /api/v1/admin/sources
- POST /api/v1/admin/sources
- POST /api/v1/admin/sources/{id}/enable
- GET /api/v1/admin/jobs
- POST /api/v1/admin/jobs/{id}/decision

Admin routes require a Bearer token. Jobs are public only after moderation approval.
