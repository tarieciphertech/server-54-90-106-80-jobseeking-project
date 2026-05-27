from app import celery
from app.services.scrapers import run_default_feeds


@celery.task(name="run_scraper_task")
def run_scraper_task():
    return run_default_feeds()
