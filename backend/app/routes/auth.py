import hashlib
from fastapi import APIRouter, Depends, HTTPException, Request, status
import redis
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db import get_db
from app.models import User
from app.schemas import LoginRequest, TokenResponse
from app.security import create_access_token, verify_password

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    client_ip = request.client.host if request.client else "unknown"
    identity = hashlib.sha256(f"{client_ip}:{payload.email.lower()}".encode()).hexdigest()
    client = redis.Redis.from_url(settings.redis_url, socket_connect_timeout=2, socket_timeout=2)
    try:
        attempts = client.incr(f"cypher:login-attempt:{identity}")
        if attempts == 1:
            client.expire(f"cypher:login-attempt:{identity}", 900)
        if attempts > 10:
            raise HTTPException(status_code=429, detail="Too many sign-in attempts. Try again in 15 minutes.")
    except redis.RedisError:
        raise HTTPException(status_code=503, detail="Authentication service temporarily unavailable.")
    finally:
        client.close()

    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if not user or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
    token, ttl = create_access_token(str(user.id), user.role)
    return TokenResponse(access_token=token, expires_in=ttl, role=user.role)
