"""Seed disabled indexed-search sources for the private Vacancy Radar."""
from alembic import op
import sqlalchemy as sa

revision = "0005_seed_radar_search_sources"
down_revision = "0004_intel_actions"
branch_labels = None
depends_on = None

ENDPOINT = "https://api.search.brave.com/res/v1/web/search"
PERMISSION = (
    "Uses the Brave Search API to retrieve public search-result titles, snippets and URLs. "
    "It does not fetch or scrape TikTok pages, access logged-in feeds, or bypass platform controls. "
    "Administrator must configure BRAVE_SEARCH_API_KEY and review the provider terms before enabling."
)


def upgrade():
    op.get_bind().execute(sa.text("""
        INSERT INTO sources
            (name, source_type, platform, market, search_terms, base_url, access_method,
             permission_notes, enabled, scan_interval_minutes, created_at)
        VALUES
            (:zw_name, 'search_api', 'website', 'Zimbabwe', :zw_terms, :endpoint,
             'brave_search_api', :permission, false, 360, now()),
            (:bw_name, 'search_api', 'website', 'Botswana', :bw_terms, :endpoint,
             'brave_search_api', :permission, false, 360, now())
    """), {
        "zw_name": "Indexed vacancy search — Zimbabwe",
        "bw_name": "Indexed vacancy search — Botswana",
        "zw_terms": 'site:tiktok.com "job vacancy" Zimbabwe OR Harare\nsite:tiktok.com "hiring" Zimbabwe OR Bulawayo\nsite:tiktok.com "graduate trainee" Zimbabwe OR internship\nsite:tiktok.com "software developer" Zimbabwe OR "IT support"\nZimbabwe jobs graduate trainee internship software developer IT support\nZimbabwe job vacancies hiring opportunities careers all sectors',
        "bw_terms": 'site:tiktok.com "job vacancy" Botswana OR Gaborone\nsite:tiktok.com "hiring" Botswana OR Francistown\nsite:tiktok.com "graduate trainee" Botswana OR internship\nsite:tiktok.com "software developer" Botswana OR "IT support"\nBotswana jobs graduate trainee internship software developer IT support\nBotswana job vacancies hiring opportunities careers all sectors',
        "endpoint": ENDPOINT,
        "permission": PERMISSION,
    })


def downgrade():
    bind = op.get_bind()
    bind.execute(sa.text("""
        DELETE FROM job_sources WHERE source_item_id IN (
            SELECT id FROM source_items WHERE source_id IN (
                SELECT id FROM sources WHERE name IN ('Indexed vacancy search — Zimbabwe', 'Indexed vacancy search — Botswana')
            )
        )
    """))
    bind.execute(sa.text("""
        DELETE FROM source_items WHERE source_id IN (
            SELECT id FROM sources WHERE name IN ('Indexed vacancy search — Zimbabwe', 'Indexed vacancy search — Botswana')
        )
    """))
    bind.execute(sa.text("DELETE FROM sources WHERE name IN ('Indexed vacancy search — Zimbabwe', 'Indexed vacancy search — Botswana')"))
