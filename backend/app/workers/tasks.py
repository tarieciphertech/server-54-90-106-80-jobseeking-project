from datetime import datetime, timezone
from sqlalchemy import select
from app.db import SessionLocal
from app.models import Source, SourceItem
from app.services.normalizer import canonicalise_url, content_fingerprint
from app.connectors.rss import RSSConnector
from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.dispatch_enabled_source_scans")
def dispatch_enabled_source_scans():
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc)
        sources = db.scalars(select(Source).where(Source.enabled.is_(True))).all()
        due_ids = []
        for source in sources:
            due = source.last_success_at is None or (
                (now - source.last_success_at).total_seconds() >= source.scan_interval_minutes * 60
            )
            if due:
                due_ids.append(source.id)
                scan_source.delay(source.id)
        return {"status": "dispatched", "sources_due": len(due_ids), "sources_enabled": len(sources)}
    finally:
        db.close()


@celery_app.task(name="app.workers.tasks.scan_source", autoretry_for=(Exception,), retry_backoff=True, retry_kwargs={"max_retries": 3})
def scan_source(source_id: int):
    db = SessionLocal()
    try:
        source = db.get(Source, source_id)
        if not source or not source.enabled:
            return {"status": "skipped", "reason": "source disabled or missing"}
        if source.source_type != "rss":
            return {"status": "unsupported", "source_type": source.source_type}
        connector = RSSConnector(source.base_url)
        discovered = connector.fetch()
        inserted = 0
        for item in discovered:
            existing = db.scalar(select(SourceItem).where(
                SourceItem.source_id == source.id,
                SourceItem.external_id == item.external_id,
            ))
            if existing:
                existing.observed_at = datetime.now(timezone.utc)
                continue
            canonical_url = canonicalise_url(item.url)
            fingerprint = content_fingerprint(item.title, "", "", item.text)
            db.add(SourceItem(
                source_id=source.id,
                external_id=item.external_id,
                canonical_url=canonical_url,
                title_hint=item.title[:500],
                raw_text=item.text,
                content_hash=fingerprint,
                published_at=item.published_at,
                processing_status="discovered",
            ))
            inserted += 1
        source.last_success_at = datetime.now(timezone.utc)
        db.commit()
        return {"status": "ok", "source_id": source.id, "found": len(discovered), "new_items": inserted}
    finally:
        db.close()


@celery_app.task(name="app.workers.tasks.process_source_item")
def process_source_item(source_item_id: int):
    # Extraction and moderation pipeline is intentionally separate from ingestion.
    return {"status": "queued_for_extraction", "source_item_id": source_item_id}
