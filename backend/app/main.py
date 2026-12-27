from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.routes import admin, auth, jobs

app = FastAPI(
    title=settings.app_name,
    version="0.2.0",
    description="Botswana vacancy discovery and aggregation API.",
    docs_url="/docs" if settings.environment != "production" else None,
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth.router, prefix=settings.api_v1_prefix)
app.include_router(admin.router, prefix=settings.api_v1_prefix)
app.include_router(jobs.router, prefix=settings.api_v1_prefix)


@app.get("/health/live", tags=["health"])
def liveness():
    return {"status": "ok", "service": "api"}


@app.get("/health/ready", tags=["health"])
def readiness():
    from sqlalchemy import text
    from sqlalchemy.exc import SQLAlchemyError
    from app.db import engine
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ready", "database": "reachable"}
    except SQLAlchemyError:
        return {"status": "degraded", "database": "unreachable"}


@app.get(f"{settings.api_v1_prefix}/", tags=["system"])
def api_root():
    return {
        "name": settings.app_name,
        "version": "0.2.0",
        "country": "Botswana",
        "status": "foundation",
    }
