from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field, HttpUrl, field_validator

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=256)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    role: str

class SourceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    source_type: str = Field(pattern="^(rss|careers_page|employer_submission|official_api|public_web|social_api)$")
    platform: str = Field(default="website", pattern="^(website|tiktok|facebook|instagram)$")
    market: str = Field(default="Zimbabwe", pattern="^(Zimbabwe|Botswana)$")
    search_terms: str = Field(default="", max_length=2000)
    base_url: HttpUrl
    access_method: str = Field(min_length=3, max_length=80)
    permission_notes: str = Field(min_length=10, max_length=3000)
    scan_interval_minutes: int = Field(default=360, ge=60, le=10080)

class SourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    source_type: str
    platform: str
    market: str
    search_terms: str
    base_url: str
    access_method: str
    permission_notes: str
    enabled: bool
    scan_interval_minutes: int
    last_success_at: datetime | None

class JobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    category: str
    location: str
    employment_type: str
    salary_text: str | None
    application_url: str | None
    deadline_at: datetime | None
    first_seen_at: datetime
    publication_status: str
    risk_level: str
    extraction_confidence: int
    source_name: str | None = None
    source_url: str | None = None


class SocialSubmissionCreate(BaseModel):
    market: str = Field(pattern="^(Zimbabwe|Botswana)$")
    post_url: HttpUrl
    job_title: str = Field(default="", max_length=300)
    employer_name: str = Field(default="", max_length=250)
    submitter_email: EmailStr | None = None
    context_notes: str = Field(default="", max_length=2000)

    @field_validator("post_url")
    @classmethod
    def require_tiktok_url(cls, value: HttpUrl) -> HttpUrl:
        host = (value.host or "").lower()
        if value.scheme != "https" or not (host == "tiktok.com" or host.endswith(".tiktok.com")):
            raise ValueError("Please provide a valid HTTPS TikTok video link.")
        return value


class SocialSubmissionDecision(BaseModel):
    decision: str = Field(pattern="^(approved|rejected)$")
    review_notes: str = Field(default="", max_length=2000)


class SocialSubmissionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    platform: str
    market: str
    post_url: str
    job_title: str
    employer_name: str
    submitter_email: str | None
    context_notes: str
    status: str
    review_notes: str
    reviewed_by: str | None
    reviewed_at: datetime | None
    created_at: datetime
