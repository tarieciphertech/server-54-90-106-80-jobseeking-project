import hashlib
import re
import unicodedata
from urllib.parse import urlsplit, urlunsplit


def normalise_text(value: str | None) -> str:
    if not value:
        return ""
    value = unicodedata.normalize("NFKC", value)
    return re.sub(r"\\s+", " ", value).strip()


def canonicalise_url(value: str) -> str:
    parts = urlsplit(value.strip())
    host = (parts.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    path = parts.path.rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower() or "https", host, path, "", ""))


def content_fingerprint(title: str, employer: str | None, location: str | None, body: str) -> str:
    payload = "|".join(normalise_text(part).casefold() for part in (title, employer or "", location or "", body))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
