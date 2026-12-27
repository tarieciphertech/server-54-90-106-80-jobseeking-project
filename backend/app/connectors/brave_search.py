from urllib.parse import urlsplit
import httpx

from app.connectors.base import DiscoveredItem


class BraveSearchConnector:
    """Search a licensed web index for public vacancy pages and indexed social posts.

    This connector stores only search-result metadata and snippets. It does not
    fetch TikTok pages, access logged-in feeds, or bypass platform controls.
    """

    ENDPOINT = "https://api.search.brave.com/res/v1/web/search"
    COUNTRY = {"Zimbabwe": "ZW", "Botswana": "BW"}

    def __init__(self, api_key: str, market: str, search_terms: str = ""):
        self.api_key = api_key
        self.market = market
        self.search_terms = search_terms

    def validate_configuration(self) -> None:
        if not self.api_key:
            raise ValueError("BRAVE_SEARCH_API_KEY is not configured.")
        if self.market not in self.COUNTRY:
            raise ValueError("Search source market must be Zimbabwe or Botswana.")

    def _queries(self) -> list[str]:
        queries = [line.strip() for line in self.search_terms.splitlines() if line.strip()]
        if not queries:
            if self.market == "Zimbabwe":
                queries = [
                    'site:tiktok.com "job vacancy" Zimbabwe OR Harare',
                    'site:tiktok.com "hiring" Zimbabwe OR Bulawayo',
                    'Zimbabwe jobs software developer IT support internship graduate trainee',
                    'Zimbabwe job vacancies hiring opportunities careers all sectors',
                ]
            else:
                queries = [
                    'site:tiktok.com "job vacancy" Botswana OR Gaborone',
                    'site:tiktok.com "hiring" Botswana OR Francistown',
                    'Botswana jobs software developer IT support internship graduate trainee',
                    'Botswana job vacancies hiring opportunities careers all sectors',
                ]
        return queries[:6]

    def fetch(self) -> list[DiscoveredItem]:
        self.validate_configuration()
        discovered: dict[str, DiscoveredItem] = {}
        headers = {
            "Accept": "application/json",
            "X-Subscription-Token": self.api_key,
        }
        with httpx.Client(timeout=httpx.Timeout(20.0, connect=8.0), follow_redirects=False) as client:
            for query in self._queries():
                response = client.get(
                    self.ENDPOINT,
                    headers=headers,
                    params={
                        "q": query,
                        "country": self.COUNTRY[self.market],
                        "search_lang": "en",
                        "count": 20,
                        "safesearch": "moderate",
                        "text_decorations": "false",
                    },
                )
                response.raise_for_status()
                payload = response.json()
                for result in payload.get("web", {}).get("results", []):
                    url = (result.get("url") or "").strip()
                    title = (result.get("title") or "").strip()
                    snippet = (result.get("description") or "").strip()
                    parts = urlsplit(url)
                    if parts.scheme != "https" or not parts.hostname or not title:
                        continue
                    if parts.hostname == "api.search.brave.com":
                        continue
                    discovered[url] = DiscoveredItem(
                        external_id=url,
                        url=url,
                        title=title[:500],
                        text=(snippet + "\nSearch query: " + query)[:5000],
                    )
        return list(discovered.values())
