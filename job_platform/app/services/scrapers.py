"""Simple scraping utilities for ingesting external job feeds.

This module provides a lightweight RSS/Atom feed parser and a runner to
save results into the `ExternalJob` model. It's intentionally conservative:
it parses RSS/Atom items and stores the title/link/pubDate/description.
"""
import logging
from datetime import datetime
import requests
import xml.etree.ElementTree as ET
from html import unescape
from bs4 import BeautifulSoup
import json
import re

from ..extensions import db
from ..models.external_job import ExternalJob

logger = logging.getLogger(__name__)


def geocode_location(location_text):
    """Best-effort forward geocode using Nominatim. Returns (lat, lon) or (None, None)."""
    if not location_text:
        return None, None
    try:
        url = 'https://nominatim.openstreetmap.org/search'
        params = {'q': location_text, 'format': 'jsonv2', 'limit': 1}
        resp = requests.get(url, params=params, timeout=8, headers={'User-Agent': 'JobPlatformGeocoder/1.0'})
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, list) and data:
            lat = float(data[0].get('lat'))
            lon = float(data[0].get('lon'))
            return lat, lon
    except Exception:
        logger.debug('Geocode failed for %s', location_text)
    return None, None


def parse_rss_feed(feed_url, source_name=None, max_items=50):
    """Fetch an RSS/Atom feed and yield parsed items.

    Yields dicts with keys: title, link, description, pubDate, guid (optional)
    """
    try:
        resp = requests.get(feed_url, timeout=15, headers={'User-Agent': 'JobPlatformScraper/1.0'})
        resp.raise_for_status()
    except Exception as e:
        logger.error('Failed to fetch feed %s: %s', feed_url, e)
        return

    content = resp.content
    # Try to parse XML
    try:
        root = ET.fromstring(content)
    except ET.ParseError as e:
        logger.error('Failed to parse feed XML from %s: %s', feed_url, e)
        return

    # Support RSS <channel><item> and Atom <entry>
    items = []
    if root.tag.lower().endswith('rss') or root.find('channel') is not None:
        channel = root.find('channel') or root
        for item in channel.findall('item'):
            it = _parse_rss_item(item)
            if it:
                items.append(it)
    else:
        # Atom feed
        for entry in root.findall('{http://www.w3.org/2005/Atom}entry'):
            it = _parse_atom_entry(entry)
            if it:
                items.append(it)

    # yield up to max_items
    for i, it in enumerate(items[:max_items]):
        it['source'] = source_name or feed_url
        yield it


def _get_text(node, tag_candidates):
    for tag in tag_candidates:
        el = node.find(tag)
        if el is not None and el.text:
            return unescape(el.text.strip())
    return None


def _parse_rss_item(item):
    title = _get_text(item, ['title'])
    link = _get_text(item, ['link'])
    description = _get_text(item, ['description', 'content:encoded'])
    pubDate = _get_text(item, ['pubDate', 'dc:date'])
    guid = _get_text(item, ['guid'])

    location = _get_text(item, ['location', 'geo:location', 'job:location'])

    return {
        'title': title or '(no title)',
        'link': link or '',
        'description': description or '',
        'location': location,
        'pubDate': _parse_date(pubDate),
        'guid': guid,
    }


def _parse_atom_entry(entry):
    ns = '{http://www.w3.org/2005/Atom}'
    title_el = entry.find(f'{ns}title')
    link_el = entry.find(f"{ns}link")
    summary_el = entry.find(f'{ns}summary') or entry.find(f'{ns}content')
    updated_el = entry.find(f'{ns}updated') or entry.find(f'{ns}published')

    title = title_el.text.strip() if title_el is not None and title_el.text else '(no title)'
    href = link_el.get('href') if link_el is not None and link_el.get('href') else ''
    description = summary_el.text.strip() if summary_el is not None and summary_el.text else ''
    return {'title': title, 'link': href, 'description': description, 'pubDate': _parse_date(updated_el.text if updated_el is not None else None), 'guid': None}


def _parse_date(datestr):
    if not datestr:
        return None
    try:
        # Try RFC822 / RFC1123
        from email.utils import parsedate_to_datetime
        return parsedate_to_datetime(datestr)
    except Exception:
        try:
            # Fallback ISO
            return datetime.fromisoformat(datestr)
        except Exception:
            return None


def save_feed_entries(feed_url, source_name=None, max_items=50):
    """Fetch feed and save new entries to `ExternalJob` with simple dedupe on URL."""
    created = 0
    for item in parse_rss_feed(feed_url, source_name=source_name, max_items=max_items):
        url = item.get('link') or item.get('guid')
        if not url:
            continue

        # dedupe by URL
        exists = ExternalJob.query.filter_by(url=url).first()
        if exists:
            logger.debug('Skipping existing job %s', url)
            continue

        lat, lon = None, None
        if item.get('location'):
            lat, lon = geocode_location(item.get('location'))

        ej = ExternalJob(
            source=item.get('source'),
            external_id=item.get('guid'),
            title=item.get('title'),
            company=None,
            location=item.get('location'),
            latitude=lat,
            longitude=lon,
            description=item.get('description'),
            url=url,
            posted_at=item.get('pubDate'),
            raw=None
        )
        db.session.add(ej)
        created += 1

    try:
        if created:
            db.session.commit()
            logger.info('Saved %d new jobs from %s', created, feed_url)
    except Exception as e:
        db.session.rollback()
        logger.error('Failed to commit scraped jobs: %s', e)

    return created


def run_default_feeds():
    """A convenience runner that scrapes a few configured RSS feeds.

    Update this list with the feeds you want to monitor.
    
    Available feeds:
    - We Work Remotely: Remote programming jobs worldwide
    - Remote OK: Various remote job categories
    - Stack Overflow: Developer jobs
    - GitHub Jobs: Developer positions via GitHub
    - Authentic Jobs: Creative and tech jobs
    """
    feeds = [
        # Remote jobs
        ('https://weworkremotely.com/categories/remote-programming-jobs.rss', 'weworkremotely'),
        ('https://remoteok.com/remote-jobs.rss', 'remoteok'),
        
        # Tech jobs
        ('https://stackoverflow.com/jobs/feed', 'stackoverflow'),
        ('https://github.com/jobs.atom', 'github'),
        
        # Creative & Design
        ('https://www.authenticjobs.com/feed/', 'authenticjobs'),
        
        # Add more sources here as needed:
        # ('https://your-custom-feed.com/jobs.rss', 'custom_source'),
    ]

    total = 0
    for url, name in feeds:
        try:
            added = save_feed_entries(url, source_name=name, max_items=100)
            total += added
            logger.info('Successfully scraped %d jobs from %s', added, name)
        except Exception as e:
            logger.error('Error scraping %s: %s', url, e)

    # Social/listing pages (best-effort scraping; many social sites are JS-heavy)
    social_listings = [
        ('https://www.linkedin.com/jobs/search?keywords=remote', 'linkedin'),
        ('https://www.facebook.com/jobs', 'facebook'),
    ]

    for url, name in social_listings:
        try:
            added = save_listing_entries(url, source_name=name, max_items=80)
            total += added
            logger.info('Successfully scraped %d listings from %s', added, name)
        except Exception as e:
            logger.error('Error scraping listing %s: %s', url, e)

    logger.info('Total jobs scraped: %d', total)
    return total


def parse_job_listing_page(listing_url, source_name=None, max_items=30):
    """A simple HTML scraper that looks for common job card patterns.

    This is a best-effort scraper: it extracts links, titles, company, and snippet
    from typical job listing pages. For production use, write site-specific parsers.
    """
    try:
        resp = requests.get(listing_url, timeout=15, headers={'User-Agent': 'JobPlatformScraper/1.0'})
        resp.raise_for_status()
    except Exception as e:
        logger.error('Failed to fetch listing page %s: %s', listing_url, e)
        return []

    soup = BeautifulSoup(resp.text, 'html.parser')
    results = []

    # First attempt: extract structured JSON-LD JobPosting entries (LinkedIn, FB, others)
    def _extract_jsonld_jobs(soup):
        out = []
        for script in soup.find_all('script', type='application/ld+json'):
            try:
                data = json.loads(script.string or script.get_text() or '{}')
            except Exception:
                continue

            # data can be a list or single object
            entries = data if isinstance(data, list) else [data]
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                t = entry.get('@type') or entry.get('type')
                if isinstance(t, list):
                    is_job = 'JobPosting' in t
                else:
                    is_job = (t == 'JobPosting')

                if not is_job:
                    # some pages nest job postings under graph
                    graph = entry.get('@graph') or entry.get('graph')
                    if graph and isinstance(graph, list):
                        for node in graph:
                            if node.get('@type') == 'JobPosting':
                                entry = node
                                is_job = True
                                break

                if not is_job:
                    continue

                title = entry.get('title') or entry.get('name')
                link = entry.get('url') or listing_url
                desc = entry.get('description') or ''
                company = None
                hiring = entry.get('hiringOrganization') or {}
                if isinstance(hiring, dict):
                    company = hiring.get('name')

                # try to extract location
                location = None
                jl = entry.get('jobLocation') or entry.get('jobLocationType')
                if jl:
                    if isinstance(jl, list):
                        jl = jl[0]
                    if isinstance(jl, dict):
                        addr = jl.get('address') or {}
                        if isinstance(addr, dict):
                            location = ', '.join(filter(None, [addr.get('addressLocality'), addr.get('addressRegion'), addr.get('addressCountry')]))

                out.append({'title': title, 'link': link, 'description': desc, 'company': company, 'location': location, 'source': source_name or listing_url})
        return out

    # try structured first
    try:
        structured = _extract_jsonld_jobs(soup)
        if structured:
            results.extend(structured[:max_items])
    except Exception:
        structured = []

    # Common patterns: .job, .job-card, .listing, .job-listing
    selectors = ['.job', '.job-card', '.job-listing', '.listing', '.result']
    cards = []
    for sel in selectors:
        found = soup.select(sel)
        if found:
            cards = found
            break

    if not cards:
        # fallback: find article tags with links
        cards = soup.find_all('article')[:max_items]

    for card in cards[:max_items]:
        # title
        title = None
        a = card.find('a')
        if a and a.text:
            title = a.text.strip()
            link = a.get('href')
        else:
            # try header
            h = card.find(['h2', 'h3', 'h4'])
            title = h.text.strip() if h and h.text else None
            link = h.find('a').get('href') if h and h.find('a') else None

        company = None
        comp = card.select_one('.company') or card.select_one('.company-name')
        if comp and comp.text:
            company = comp.text.strip()

        snippet = ''
        desc = card.select_one('.description') or card.select_one('.summary') or card.select_one('.job-snippet')
        if desc and desc.text:
            snippet = desc.text.strip()

        # Try to pull location text from common selectors
        if not company:
            comp = card.select_one('.company') or card.select_one('.company-name') or card.select_one('.hiring-company')
            if comp and comp.text:
                company = comp.text.strip()

        location = None
        loc_el = card.select_one('.location') or card.select_one('.job-location') or card.select_one('.jobmeta .location')
        if loc_el and loc_el.text:
            location = loc_el.text.strip()

        # normalize link
        if link and link.startswith('/'):
            from urllib.parse import urljoin
            link = urljoin(listing_url, link)

        results.append({'title': title or '(no title)', 'link': link or '', 'description': snippet, 'company': company, 'location': location, 'source': source_name or listing_url})

    return results


def save_listing_entries(listing_url, source_name=None, max_items=30):
    items = parse_job_listing_page(listing_url, source_name=source_name, max_items=max_items)
    created = 0
    for it in items:
        url = it.get('link')
        if not url:
            continue
        exists = ExternalJob.query.filter_by(url=url).first()
        if exists:
            logger.debug('Skipping existing listing %s', url)
            continue
        lat, lon = None, None
        if it.get('location'):
            lat, lon = geocode_location(it.get('location'))

        ej = ExternalJob(
            source=it.get('source'),
            external_id=None,
            title=it.get('title'),
            company=it.get('company'),
            location=it.get('location'),
            latitude=lat,
            longitude=lon,
            description=it.get('description'),
            url=url,
            posted_at=None,
            raw=None
        )
        db.session.add(ej)
        created += 1

    try:
        if created:
            db.session.commit()
            logger.info('Saved %d new listings from %s', created, listing_url)
    except Exception as e:
        db.session.rollback()
        logger.error('Failed to commit listing entries: %s', e)

    return created
