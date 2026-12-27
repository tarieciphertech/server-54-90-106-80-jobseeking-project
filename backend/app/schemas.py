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
    source_type: str = Field(pattern="^(rss|careers_page|employer_submission|official_api|public_web|social_api|search_api)$")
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


class IntelPreferencesIn(BaseModel):
    markets: list[str] = Field(min_length=1, max_length=2)
    categories: list[str] = Field(min_length=1, max_length=20)
    keywords: str = Field(default="", max_length=2000)

    @field_validator("markets")
    @classmethod
    def validate_markets(cls, values):
        allowed = {"Zimbabwe", "Botswana"}
        if any(value not in allowed for value in values) or len(set(values)) != len(values):
            raise ValueError("Markets must be Zimbabwe and/or Botswana.")
        return values

    @field_validator("categories")
    @classmethod
    def validate_categories(cls, values):
        allowed = {"Software development", "IT support", "Cybersecurity", "Networking", "Remote tech jobs", "Graduate trainee programmes", "Internships", "Any job opportunity"}
        if any(value not in allowed for value in values) or len(set(values)) != len(values):
            raise ValueError("One or more vacancy categories are not supported.")
        return values


class IntelPreferencesOut(BaseModel):
    markets: list[str]
    categories: list[str]
    keywords: str


class IntelOpportunityOut(BaseModel):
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
    source_name: str | None
    source_url: str | None
    relevance_score: int
    match_reasons: list[str]
    saved: bool = False
