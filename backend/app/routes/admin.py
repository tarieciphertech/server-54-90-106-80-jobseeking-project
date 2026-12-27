from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db import get_db
from app.dependencies import require_admin, require_reviewer
from app.models import AuditEvent, Job, Source, User
from app.schemas import SourceCreate, SourceOut
from app.core.config import settings

router = APIRouter(prefix="/admin", tags=["administration"])

@router.get("/sources", response_model=list[SourceOut])
def list_sources(_: User = Depends(require_reviewer), db: Session = Depends(get_db)):
    return list(db.scalars(select(Source).order_by(Source.name)).all())

@router.post("/sources", response_model=SourceOut, status_code=201)
def create_source(payload: SourceCreate, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    if not str(payload.base_url).startswith("https://"):
        raise HTTPException(status_code=400, detail="Only HTTPS sources can be registered.")
    if payload.platform in {"tiktok", "facebook", "instagram"} and payload.source_type != "social_api":
        raise HTTPException(status_code=400, detail="Social platforms must use the authorised social API connector.")
    if payload.source_type == "social_api" and payload.platform == "website":
        raise HTTPException(status_code=400, detail="Choose TikTok, Facebook or Instagram for a social connector.")
    if payload.source_type == "search_api" and (payload.base_url.host != "api.search.brave.com" or payload.base_url.path != "/res/v1/web/search"):
        raise HTTPException(status_code=400, detail="Search API sources must use the official Brave Search Web endpoint.")
    source = Source(**payload.model_dump(mode="json"), enabled=False)
    db.add(source); db.flush()
    db.add(AuditEvent(actor_id=str(user.id), action="source.created_disabled", object_type="source", object_id=str(source.id)))
    db.commit(); db.refresh(source)
    return source

@router.post("/sources/{source_id}/enable", response_model=SourceOut)
def enable_source(source_id: int, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    source = db.get(Source, source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    if len(source.permission_notes.strip()) < 10:
        raise HTTPException(status_code=400, detail="Document source permission basis before enabling")
    if source.source_type == "social_api":
        raise HTTPException(status_code=400, detail="Social connector is registered but cannot be enabled until approved API access and server-side credentials are configured.")
    if source.source_type == "search_api" and not settings.brave_search_api_key:
        raise HTTPException(status_code=400, detail="Configure BRAVE_SEARCH_API_KEY on the server before enabling search discovery.")
    if source.source_type not in {"rss", "public_web", "search_api"}:
        raise HTTPException(status_code=400, detail="This connector is registered but not implemented in this release.")
    source.enabled = True
    db.add(AuditEvent(actor_id=str(user.id), action="source.enabled", object_type="source", object_id=str(source.id)))
    db.commit(); db.refresh(source)
    return source

@router.get("/jobs")
def review_queue(_: User = Depends(require_reviewer), db: Session = Depends(get_db)):
    jobs = db.scalars(select(Job).where(Job.publication_status == "needs_review").order_by(Job.first_seen_at.desc()).limit(100)).all()
    return [{"id": j.id, "title": j.title, "description": j.description, "category": j.category,
        "location": j.location, "employment_type": j.employment_type, "application_url": j.application_url,
        "deadline_at": j.deadline_at, "risk_level": j.risk_level,
        "extraction_confidence": j.extraction_confidence, "first_seen_at": j.first_seen_at} for j in jobs]

@router.post("/jobs/{job_id}/decision")
def decide_job(job_id: int, decision: str, reason: str = "", user: User = Depends(require_reviewer), db: Session = Depends(get_db)):
    if decision not in {"approved", "rejected"}:
        raise HTTPException(status_code=400, detail="Decision must be approved or rejected")
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    job.publication_status = "published" if decision == "approved" else "rejected"
    from app.models import Review
    db.add(Review(job_id=job.id, reviewer_id=str(user.id), decision=decision, reason=reason))
    db.add(AuditEvent(actor_id=str(user.id), action=f"job.{decision}", object_type="job", object_id=str(job.id)))
    db.commit()
    return {"id": job.id, "publication_status": job.publication_status}
