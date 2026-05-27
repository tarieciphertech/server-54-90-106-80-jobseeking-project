"""
Flask CLI commands for job scraping management.

Usage:
    flask scrape-jobs                   # Run all default scrapers
    flask scrape-jobs --list            # List all scraped jobs
    flask scrape-jobs --stats           # Show scraper statistics
    flask scrape-jobs --clean           # Remove old jobs (older than 30 days)
"""

import click
from datetime import datetime, timedelta
from flask import current_app
from flask.cli import with_appcontext


def init_cli(app):
    """Register CLI commands with the Flask app."""
    
    @app.cli.command('scrape-jobs')
    @click.option('--list', is_flag=True, help='List latest scraped jobs')
    @click.option('--stats', is_flag=True, help='Show statistics')
    @click.option('--clean', is_flag=True, help='Clean old jobs')
    @with_appcontext
    def scrape_command(list, stats, clean):
        """Manage job scraping."""
        from app.services.scrapers import run_default_feeds
        from app.models.external_job import ExternalJob
        from app.extensions import db
        
        if list:
            # List jobs
            click.echo("\nLatest Scraped Jobs:")
            click.echo("-" * 80)
            jobs = ExternalJob.query.order_by(
                ExternalJob.scraped_at.desc()
            ).limit(20).all()
            
            if not jobs:
                click.echo("No jobs scraped yet. Run without options to scrape.")
                return
            
            for job in jobs:
                click.echo(f"\n{job.title}")
                click.echo(f"  Company: {job.company or 'N/A'}")
                click.echo(f"  Source: {job.source}")
                click.echo(f"  URL: {job.url}")
        
        elif stats:
            # Show statistics
            click.echo("\nScraper Statistics:")
            click.echo("-" * 80)
            
            total = ExternalJob.query.count()
            active = ExternalJob.query.filter_by(is_active=True).count()
            
            click.echo(f"Total jobs: {total}")
            click.echo(f"Active jobs: {active}")
            click.echo(f"Inactive jobs: {total - active}")
            
            # By source
            click.echo("\nJobs by source:")
            sources = db.session.query(
                ExternalJob.source,
                db.func.count(ExternalJob.id)
            ).group_by(ExternalJob.source).all()
            
            if sources:
                for src, cnt in sources:
                    click.echo(f"  {src}: {cnt}")
            else:
                click.echo("  No scraped jobs yet")
            
            # Oldest job
            oldest = ExternalJob.query.order_by(ExternalJob.scraped_at).first()
            if oldest:
                click.echo(f"\nOldest job: {oldest.scraped_at}")
            
            # Newest job
            newest = ExternalJob.query.order_by(
                ExternalJob.scraped_at.desc()
            ).first()
            if newest:
                click.echo(f"Newest job: {newest.scraped_at}")
        
        elif clean:
            # Clean old jobs
            cutoff = datetime.utcnow() - timedelta(days=30)
            old_jobs = ExternalJob.query.filter(
                ExternalJob.scraped_at < cutoff
            ).count()
            
            if old_jobs > 0:
                if click.confirm(
                    f"Delete {old_jobs} jobs older than 30 days?",
                    default=False
                ):
                    ExternalJob.query.filter(
                        ExternalJob.scraped_at < cutoff
                    ).delete()
                    db.session.commit()
                    click.echo(f"✅ Deleted {old_jobs} old jobs")
                else:
                    click.echo("Cancelled")
            else:
                click.echo("No old jobs to clean")
        
        else:
            # Run default scrapers
            click.echo("Running default scrapers...")
            click.echo("-" * 80)
            count = run_default_feeds()
            click.echo(f"✅ Added {count} new jobs")
            
            # Show summary
            total = ExternalJob.query.count()
            active = ExternalJob.query.filter_by(is_active=True).count()
            click.echo(f"\nTotal jobs in database: {total}")
            click.echo(f"Active jobs: {active}")
