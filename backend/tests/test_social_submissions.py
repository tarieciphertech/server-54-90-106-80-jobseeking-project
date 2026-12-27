import pytest
from pydantic import ValidationError

from app.schemas import SocialSubmissionCreate


def test_accepts_public_tiktok_video_url():
    payload = SocialSubmissionCreate(
        market="Zimbabwe",
        post_url="https://www.tiktok.com/@employer/video/123456789",
    )
    assert payload.post_url.host == "www.tiktok.com"


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/video/123",
        "https://tiktok.com.evil.example/video/123",
        "http://www.tiktok.com/@employer/video/123",
    ],
)
def test_rejects_non_tiktok_or_non_https_url(url):
    with pytest.raises(ValidationError):
        SocialSubmissionCreate(market="Botswana", post_url=url)


def test_rejects_unsupported_market():
    with pytest.raises(ValidationError):
        SocialSubmissionCreate(
            market="South Africa",
            post_url="https://www.tiktok.com/@employer/video/123456789",
        )
