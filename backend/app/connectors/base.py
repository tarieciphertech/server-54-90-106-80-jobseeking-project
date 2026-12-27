from dataclasses import dataclass
from datetime import datetime


@dataclass
class DiscoveredItem:
    external_id: str
    url: str
    title: str
    text: str
    published_at: datetime | None = None


class SourceConnector:
    """Base contract for permitted public vacancy sources."""

    def fetch(self) -> list[DiscoveredItem]:
        raise NotImplementedError

    def validate_configuration(self) -> None:
        raise NotImplementedError
