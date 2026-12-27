import hashlib
import ipaddress
import socket
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser
import httpx
from bs4 import BeautifulSoup
from app.connectors.base import DiscoveredItem, SourceConnector

class PublicWebConnector(SourceConnector):
    """Single-page HTTPS collector requiring a documented permission basis and robots.txt allow."""
    MAX_BYTES=3*1024*1024
    USER_AGENT="CypherJobBoardBot/1.0 (+https://jobboard.co.zw/crawler)"
    def __init__(self,url:str): self.url=url
    def _validate_host(self):
        parts=urlsplit(self.url)
        if parts.scheme!="https" or not parts.hostname or parts.username or parts.password:
            raise ValueError("Public web sources must use HTTPS without embedded credentials.")
        try: addresses=socket.getaddrinfo(parts.hostname,parts.port or 443,type=socket.SOCK_STREAM)
        except socket.gaierror as exc: raise ValueError("Source host could not be resolved.") from exc
        for address in addresses:
            if not ipaddress.ip_address(address[4][0]).is_global: raise ValueError("Source host resolves to a non-public network address.")
        return parts
    def validate_configuration(self): self._validate_host()
    def fetch(self)->list[DiscoveredItem]:
        parts=self._validate_host(); robots_url=f"{parts.scheme}://{parts.netloc}/robots.txt"
        with httpx.Client(headers={"User-Agent":self.USER_AGENT},timeout=httpx.Timeout(15.0,connect=5.0),follow_redirects=False) as client:
            robots=client.get(robots_url)
            if robots.status_code==200:
                parser=RobotFileParser(); parser.set_url(robots_url); parser.parse(robots.text.splitlines())
                if not parser.can_fetch(self.USER_AGENT,self.url): raise PermissionError("robots.txt does not permit this crawler to fetch this URL.")
            elif robots.status_code not in {404,410}: raise PermissionError(f"robots.txt could not be checked (HTTP {robots.status_code}); scan stopped.")
            response=client.get(self.url,headers={"Accept":"text/html,application/xhtml+xml"}); response.raise_for_status()
            if len(response.content)>self.MAX_BYTES: raise ValueError("Page exceeded the 3 MB safety limit.")
            if "text/html" not in response.headers.get("content-type",""): raise ValueError("Public web connector accepts HTML pages only.")
        soup=BeautifulSoup(response.text,"html.parser")
        for node in soup(["script","style","noscript","svg","nav","footer","header"]): node.decompose()
        title=soup.title.get_text(" ",strip=True) if soup.title else parts.hostname
        text=soup.get_text(" ",strip=True)[:20000]
        if not text: return []
        external_id=hashlib.sha256((self.url+text[:2000]).encode("utf-8")).hexdigest()
        return [DiscoveredItem(external_id=external_id,url=self.url,title=title[:500],text=text)]
