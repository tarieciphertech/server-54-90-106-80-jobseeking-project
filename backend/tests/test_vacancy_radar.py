from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.connectors.brave_search import BraveSearchConnector
from app.schemas import IntelPreferencesIn
from app.services.job_extractor import extract_job
from app.routes.intel import _score


def test_remote_technology_vacancy_is_extracted_without_locality_keyword():
    result = extract_job(
        "Remote Python Developer",
        "Work remotely from anywhere. Python, APIs and PostgreSQL experience required.",
        "https://example.com/jobs/remote-python",
        market="Zimbabwe",
    )
    assert result is not None
    assert result["location"] == "Remote"


def test_vacancy_radar_scores_remote_technology_match():
    job = SimpleNamespace(
        title="Remote Python Developer",
        description="Work from home building APIs with Python.",
        category="Technology",
        location="Remote",
        extraction_confidence=75,
        risk_level="unknown",
        deadline_at=None,
        first_seen_at=datetime.now(timezone.utc),
    )
    result = _score(
        job,
        "Zimbabwe",
        ["Zimbabwe", "Botswana"],
        ["Software development", "Remote tech jobs", "Any job opportunity"],
        "",
    )
    assert result is not None
    score, reasons = result
    assert score >= 75
    assert "Remote-friendly" in reasons


def test_preferences_accept_configured_markets_and_categories():
    preferences = IntelPreferencesIn(
        markets=["Zimbabwe", "Botswana"],
        categories=["Software development", "Any job opportunity"],
        keywords="Python, junior developer",
    )
    assert preferences.markets == ["Zimbabwe", "Botswana"]


def test_preferences_reject_unknown_market():
    with pytest.raises(ValidationError):
        IntelPreferencesIn(markets=["South Africa"], categories=["Any job opportunity"])


def test_brave_search_connector_requires_server_api_key():
    connector = BraveSearchConnector("", "Zimbabwe")
    with pytest.raises(ValueError, match="BRAVE_SEARCH_API_KEY"):
        connector.validate_configuration()


def test_brave_search_connector_has_tiktok_and_general_vacancy_queries():
    connector = BraveSearchConnector("test-key", "Botswana")
    queries = connector._queries()
    assert any("site:tiktok.com" in query for query in queries)
    assert any("graduate trainee" in query for query in queries)


def test_search_query_context_is_not_shown_as_vacancy_description():
    result = extract_job(
        "Graduate Trainee Programme",
        "Applications are open in Harare. Search query: site:tiktok.com graduate trainee Zimbabwe",
        "https://www.tiktok.com/@employer/video/123456789",
        market="Zimbabwe",
    )
    assert result is not None
    assert "Search query:" not in result["description"]
