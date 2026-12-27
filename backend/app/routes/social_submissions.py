import hashlib
from datetime import datetime, timezone

import redis
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db import get_db
from app.dependencies import require_reviewer
from app.models import AuditEvent, SocialSubmission, User
from app.schemas import SocialSubmissionCreate, SocialSubmissionDecision, SocialSubmissionOut

router = APIRouter(tags=["social submissions"])


@router.post("/social-submissions", response_model=SocialSubmissionOut, status_code=status.HTTP_201_CREATED)
def submit_social_vacancy(
    payload: SocialSubmissionCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    # Rate-limit anonymous submissions without storing the submitter's raw IP address.
    client_ip = request.headers.get("x-real-ip") or (request.client.host if request.client else "unknown")
    ip_key = hashlib.sha256(client_ip.encode()).hexdigest()
    client = redis.Redis.from_url(settings.redis_url, socket_connect_timeout=2, socket_timeout=2)
    try:
        key = f"jobboard:social-submission:{ip_key}"
        count = client.incr(key)
        if count == 1:
            client.expire(key, 3600)
        if count > 5:
            raise HTTPException(status_code=429, detail="Submission limit reached. Please try again later.")
    except redis.RedisError:
        raise HTTPException(status_code=503, detail="Submission service is temporarily unavailable.")
    finally:
        client.close()

    submission = SocialSubmission(
        platform="tiktok",
        market=payload.market,
        post_url=str(payload.post_url),
        job_title=payload.job_title.strip(),
        employer_name=payload.employer_name.strip(),
        submitter_email=str(payload.submitter_email) if payload.submitter_email else None,
        context_notes=payload.context_notes.strip(),
    )
    db.add(submission)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="This TikTok link has already been submitted.")
    db.refresh(submission)
    return submission


@router.get("/admin/social-submissions", response_model=list[SocialSubmissionOut])
def list_social_submissions(
    _: User = Depends(require_reviewer),
    db: Session = Depends(get_db),
):
    return list(
        db.scalars(
            select(SocialSubmission)
            .order_by(SocialSubmission.created_at.desc())
            .limit(200)
        ).all()
    )


@router.post("/admin/social-submissions/{submission_id}/decision", response_model=SocialSubmissionOut)
def decide_social_submission(
    submission_id: int,
    payload: SocialSubmissionDecision,
    user: User = Depends(require_reviewer),
    db: Session = Depends(get_db),
):
    submission = db.get(SocialSubmission, submission_id)
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    submission.status = payload.decision
    submission.review_notes = payload.review_notes.strip()
    submission.reviewed_by = str(user.id)
    submission.reviewed_at = datetime.now(timezone.utc)
    db.add(
        AuditEvent(
            actor_id=str(user.id),
            action=f"social_submission.{payload.decision}",
            object_type="social_submission",
            object_id=str(submission.id),
        )
    )
    db.commit()
    db.refresh(submission)
    return submission
