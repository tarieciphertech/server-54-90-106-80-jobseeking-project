from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.dispatch_enabled_source_scans")
def dispatch_enabled_source_scans():
    # Source-specific tasks will be queued after access approval and adapter registration.
    return {"status": "idle", "reason": "No approved source adapters are enabled yet."}


@celery_app.task(name="app.workers.tasks.process_source_item")
def process_source_item(source_item_id: int):
    # Extraction and moderation pipeline is deliberately staged separately.
    return {"status": "queued_for_pipeline", "source_item_id": source_item_id}
