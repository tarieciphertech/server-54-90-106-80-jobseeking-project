import hashlib
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import feedparser
import httpx
from app.connectors.base import DiscoveredItem, SourceConnector


class RSSConnector(SourceConnector):
    """RSS/Atom adapter. Enable only for feeds whose terms permit automated retrieval."""

    def __init__(self, feed_url: str, user_agent: str = "CypherJobsIntelligence/0.1 (+contact: jobs@cyphertech.co.zw)"):
        self.feed_url = feed_url
        self.user_agent = user_agent

    def validate_configuration(self) -> None:
        if not self.feed_url.startswith(("https://", "http://")):
            raise ValueError("Feed URL must be HTTP(S).")

    def fetch(self) -> list[DiscoveredItem]:
        self.validate_configuration()
        response = httpx.get(self.feed_url, headers={"User-Agent": self.user_agent}, timeout=20, follow_redirects=True)
        response.raise_for_status()
        parsed = feedparser.parse(response.text)
        items = []
        for entry in parsed.entries:
            url = entry.get("link", "")
            title = entry.get("title", "").strip()
            summary = entry.get("summary", "") or entry.get("description", "")
            external_id = str(entry.get("id") or url or hashlib.sha256((title + summary).encode()).hexdigest())
            published = None
            raw_date = entry.get("published") or entry.get("updated")
            if raw_date:
                try:
                    published = parsedate_to_datetime(raw_date)
                    if published.tzinfo is None:
                        published = published.replace(tzinfo=timezone.utc)
                except (TypeError, ValueError, OverflowError):
                    published = None
            if url and title:
                items.append(DiscoveredItem(external_id=external_id, url=url, title=title, text=summary, published_at=published))
        return items
