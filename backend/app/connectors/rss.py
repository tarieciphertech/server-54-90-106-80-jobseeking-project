import hashlib
import ipaddress
import socket
from datetime import timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit
import feedparser
import httpx
from app.connectors.base import DiscoveredItem, SourceConnector


class RSSConnector(SourceConnector):
    """RSS/Atom adapter. Enable only for feeds whose terms permit automated retrieval."""

    MAX_BYTES = 5 * 1024 * 1024

    def __init__(self, feed_url: str, user_agent: str = "CypherJobsIntelligence/0.1 (+contact: jobs@cyphertech.co.zw)"):
        self.feed_url = feed_url
        self.user_agent = user_agent

    def validate_configuration(self) -> None:
        parts = urlsplit(self.feed_url)
        if parts.scheme != "https" or not parts.hostname or parts.username or parts.password:
            raise ValueError("RSS feeds must use HTTPS and must not contain embedded credentials.")
        try:
            addresses = socket.getaddrinfo(parts.hostname, parts.port or 443, type=socket.SOCK_STREAM)
        except socket.gaierror as exc:
            raise ValueError("RSS host could not be resolved.") from exc
        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])
            if not ip.is_global:
                raise ValueError("RSS host resolves to a non-public network address.")

    def fetch(self) -> list[DiscoveredItem]:
        self.validate_configuration()
        with httpx.Client(
            headers={"User-Agent": self.user_agent, "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml"},
            timeout=httpx.Timeout(20.0, connect=8.0),
            follow_redirects=False,
        ) as client:
            response = client.get(self.feed_url)
            response.raise_for_status()
            if len(response.content) > self.MAX_BYTES:
                raise ValueError("RSS response exceeded the 5 MB safety limit.")
            parsed = feedparser.parse(response.content)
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
            if url and title and urlsplit(url).scheme in {"https", "http"} and urlsplit(url).hostname:
                items.append(DiscoveredItem(external_id=external_id, url=url, title=title, text=summary, published_at=published))
        return items
