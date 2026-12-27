import pytest
from app.connectors.rss import RSSConnector


def test_rss_connector_requires_https():
    with pytest.raises(ValueError):
        RSSConnector("http://example.com/feed.xml").validate_configuration()


def test_rss_connector_rejects_private_ip():
    with pytest.raises(ValueError):
        RSSConnector("https://127.0.0.1/feed.xml").validate_configuration()
