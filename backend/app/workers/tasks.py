from datetime import datetime, timezone
from sqlalchemy import select
from app.db import SessionLocal
from app.core.config import settings
from app.models import Job, JobSource, Source, SourceItem
from app.services.normalizer import canonicalise_url, content_fingerprint
from app.services.job_extractor import extract_job
from app.connectors.rss import RSSConnector
from app.connectors.public_web import PublicWebConnector
from app.connectors.brave_search import BraveSearchConnector
from app.workers.celery_app import celery_app

@celery_app.task(name="app.workers.tasks.dispatch_enabled_source_scans")
def dispatch_enabled_source_scans():
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc)
        sources = db.scalars(select(Source).where(Source.enabled.is_(True))).all()
        due = []
        for source in sources:
            last = source.last_success_at
            if last and last.tzinfo is None: last = last.replace(tzinfo=timezone.utc)
            if last is None or (now - last).total_seconds() >= source.scan_interval_minutes * 60:
                due.append(source.id); scan_source.delay(source.id)
        return {"status": "dispatched", "sources_due": len(due), "sources_enabled": len(sources)}
    finally:
        db.close()

@celery_app.task(name="app.workers.tasks.scan_source", autoretry_for=(Exception,), retry_backoff=True, retry_kwargs={"max_retries": 3})
def scan_source(source_id: int):
    db = SessionLocal()
    try:
        source = db.get(Source, source_id)
        if not source or not source.enabled: return {"status": "skipped", "reason": "source disabled or missing"}
        if source.source_type == "rss": discovered = RSSConnector(source.base_url).fetch()
        elif source.source_type == "public_web": discovered = PublicWebConnector(source.base_url).fetch()
        elif source.source_type == "search_api": discovered = BraveSearchConnector(settings.brave_search_api_key, source.market, source.search_terms).fetch()
        else: return {"status": "unsupported", "source_type": source.source_type}
        inserted = []
        for item in discovered:
            existing = db.scalar(select(SourceItem).where(SourceItem.source_id == source.id, SourceItem.external_id == item.external_id))
            if existing:
                existing.observed_at = datetime.now(timezone.utc); continue
            db.add(SourceItem(source_id=source.id, external_id=item.external_id, canonical_url=canonicalise_url(item.url),
                title_hint=item.title[:500], raw_text=item.text, content_hash=content_fingerprint(item.title, "", "", item.text),
                published_at=item.published_at, processing_status="discovered"))
            db.flush()
            inserted.append(db.scalar(select(SourceItem.id).where(SourceItem.source_id == source.id, SourceItem.external_id == item.external_id)))
        source.last_success_at = datetime.now(timezone.utc); db.commit()
        for item_id in inserted: process_source_item.delay(item_id)
        return {"status": "ok", "source_id": source.id, "found": len(discovered), "new_items": len(inserted)}
    finally:
        db.close()

@celery_app.task(name="app.workers.tasks.process_source_item")
def process_source_item(source_item_id: int):
    db = SessionLocal()
    try:
        item = db.get(SourceItem, source_item_id)
        if not item: return {"status": "missing", "source_item_id": source_item_id}
        if item.processing_status in {"needs_review", "ignored"}: return {"status": item.processing_status, "source_item_id": source_item_id}
        source = db.get(Source, item.source_id)
        extracted = extract_job(item.title_hint, item.raw_text, item.canonical_url, market=source.market if source else "Zimbabwe")
        if not extracted:
            item.processing_status = "ignored"; db.commit()
            return {"status": "ignored_not_in_target_market", "source_item_id": source_item_id}
        duplicate = db.scalar(select(Job).where(Job.title == extracted["title"], Job.location == extracted["location"],
            Job.description == extracted["description"], Job.publication_status.in_(["needs_review", "approved", "published"])))
        job = duplicate or Job(**extracted, publication_status="needs_review")
        if not duplicate: db.add(job); db.flush()
        link_exists = db.scalar(select(JobSource.id).where(JobSource.job_id == job.id, JobSource.source_item_id == item.id))
        if not link_exists: db.add(JobSource(job_id=job.id, source_item_id=item.id))
        item.processing_status = "needs_review"; db.commit()
        return {"status": "needs_review", "source_item_id": source_item_id, "job_id": job.id}
    finally:
        db.close()
