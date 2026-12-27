from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Job, JobSource, Source, SourceItem
from app.schemas import JobOut

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("", response_model=list[JobOut])
def search_jobs(
    q: str | None = Query(default=None, max_length=120),
    location: str | None = Query(default=None, max_length=100),
    category: str | None = Query(default=None, max_length=100),
    limit: int = Query(default=30, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    query = select(Job).where(Job.publication_status == "published")
    if q:
        pattern = f"%{q.strip()}%"
        query = query.where(or_(Job.title.ilike(pattern), Job.description.ilike(pattern), Job.category.ilike(pattern)))
    if location:
        query = query.where(Job.location.ilike(f"%{location.strip()}%"))
    if category:
        query = query.where(Job.category.ilike(f"%{category.strip()}%"))
    query = query.order_by(Job.first_seen_at.desc()).offset(offset).limit(limit)
    jobs = list(db.scalars(query).all())
    results = []
    for job in jobs:
        provenance = db.execute(
            select(Source.name, SourceItem.canonical_url)
            .join(SourceItem, SourceItem.source_id == Source.id)
            .join(JobSource, JobSource.source_item_id == SourceItem.id)
            .where(JobSource.job_id == job.id)
            .order_by(SourceItem.observed_at.asc())
            .limit(1)
        ).first()
        record = {column.name: getattr(job, column.name) for column in Job.__table__.columns}
        record["source_name"] = provenance[0] if provenance else None
        record["source_url"] = provenance[1] if provenance else job.application_url
        results.append(record)
    return results
