from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
import redis
from app.core.config import settings
from app.db import engine
from app.routes import admin, auth, jobs, social_submissions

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
app.include_router(social_submissions.router, prefix=settings.api_v1_prefix)


@app.get("/health/live", tags=["health"])
def liveness():
    return {"status": "ok", "service": "api"}


@app.get("/health/ready", tags=["health"])
def readiness():
    checks = {"database": "unreachable", "redis": "unreachable"}
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        checks["database"] = "reachable"
    except SQLAlchemyError:
        pass
    client = redis.Redis.from_url(settings.redis_url, socket_connect_timeout=2, socket_timeout=2)
    try:
        client.ping()
        checks["redis"] = "reachable"
    except redis.RedisError:
        pass
    finally:
        client.close()
    ready = all(value == "reachable" for value in checks.values())
    return JSONResponse(
        status_code=200 if ready else 503,
        content={"status": "ready" if ready else "degraded", **checks},
    )


@app.get(f"{settings.api_v1_prefix}/", tags=["system"])
def api_root():
    return {
        "name": settings.app_name,
        "version": "0.2.0",
        "country": "Botswana",
        "status": "foundation",
    }
