#!/usr/bin/env python3
"""
Quick Start: Run Job Scrapers

This script demonstrates how to run the job scraper immediately
without needing to set up Celery. Perfect for testing!

Usage:
    python3 scraper_quickstart.py
    python3 scraper_quickstart.py --source weworkremotely
    python3 scraper_quickstart.py --url "https://custom-feed.com/jobs.rss"
"""

import sys
import os
import argparse
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent / 'job_platform'))

def main():
    parser = argparse.ArgumentParser(description='Run job scrapers manually')
    parser.add_argument('--source', help='Specific source to scrape')
    parser.add_argument('--url', help='Custom feed URL to scrape')
    parser.add_argument('--type', choices=['rss', 'html'], default='rss', help='Scraper type')
    parser.add_argument('--count', type=int, default=50, help='Max items to scrape')
    args = parser.parse_args()
    
    # Initialize Flask app
    from app import create_app
    from app.services.scrapers import (
        run_default_feeds, save_feed_entries, save_listing_entries
    )
    from app.models.external_job import ExternalJob
    
    app = create_app('development')
    
    with app.app_context():
        print("\n" + "="*60)
        print("🔍 JOB SCRAPER - QUICK START")
        print("="*60)
        
        if args.url:
            # Scrape custom URL
            print(f"\n📥 Scraping custom feed: {args.url}")
            if args.type == 'rss':
                count = save_feed_entries(
                    args.url,
                    source_name='custom',
                    max_items=args.count
                )
            else:
                count = save_listing_entries(
                    args.url,
                    source_name='custom',
                    max_items=args.count
                )
            print(f"✅ Added {count} new jobs\n")
            
        else:
            # Run default or specific source
            print("\n🚀 Starting scraper...\n")
            count = run_default_feeds()
            print(f"\n✅ Total jobs added: {count}")
        
        # Show latest jobs
        print("\n" + "-"*60)
        print("📊 LATEST SCRAPED JOBS:")
        print("-"*60)
        
        jobs = ExternalJob.query.order_by(
            ExternalJob.scraped_at.desc()
        ).limit(10).all()
        
        if not jobs:
            print("❌ No jobs found. Try running with --url option.")
        else:
            for i, job in enumerate(jobs, 1):
                print(f"\n{i}. {job.title}")
                print(f"   Company: {job.company or 'N/A'}")
                print(f"   Source: {job.source}")
                print(f"   URL: {job.url}")
                if job.description:
                    desc = job.description[:100].replace('\n', ' ') + "..."
                    print(f"   Description: {desc}")
        
        # Total stats
        print("\n" + "-"*60)
        print("📈 DATABASE STATISTICS:")
        print("-"*60)
        
        total_jobs = ExternalJob.query.count()
        active_jobs = ExternalJob.query.filter_by(is_active=True).count()
        sources = ExternalJob.query.distinct(ExternalJob.source).all()
        
        print(f"Total jobs in database: {total_jobs}")
        print(f"Active jobs: {active_jobs}")
        print(f"Unique sources: {len(sources)}")
        
        if sources:
            print("\nJobs per source:")
            for job in sources:
                count = ExternalJob.query.filter_by(source=job.source).count()
                print(f"  • {job.source}: {count} jobs")
        
        print("\n" + "="*60)
        print("✨ Scraper run complete!")
        print("="*60 + "\n")

if __name__ == '__main__':
    main()
