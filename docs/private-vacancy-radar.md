# Private Vacancy Radar

The Vacancy Radar is a private, authenticated intelligence dashboard for the account holder. It is not a public submission feature and does not automatically publish jobs to the public JobBoard portal.

## Personal discovery profile

The default profile monitors:

- Markets: Zimbabwe and Botswana.
- Categories: software development, IT support, cybersecurity, networking, remote technology roles, graduate trainee programmes, internships, and any other vacancy.
- Optional user-entered keywords are stored per authenticated account.

The profile is persisted in `intel_preferences`. Personal saved and dismissed items are stored in `intel_actions`.

## Discovery pipeline

1. Celery Beat dispatches enabled source scans on their configured intervals.
2. RSS/Atom sources use the RSS connector. Public HTML sources are checked against robots.txt and the documented permission basis.
3. The indexed-search connector uses the Brave Search API. It retrieves search-result titles, snippets and URLs, including public TikTok URLs only when those URLs are indexed and returned by the search provider.
4. Search results are not fetched from TikTok itself. The connector does not log in, read a For You feed, bypass access controls, or scrape video pages.
5. Source items are deduplicated, normalised and passed through deterministic vacancy extraction.
6. Extracted jobs remain in the private radar feed even while awaiting editorial review. The radar scores matches, preserves source links and lets the user save or dismiss each opportunity.

The search API is an indexed-web discovery layer, not a guarantee that every public TikTok video is indexed. Search results may be incomplete or stale. Where TikTok does not expose a vacancy through an authorised API or search index, the system cannot promise to find it.

## Brave Search API setup

The two initial indexed-search source records are seeded as **disabled**:

- Indexed vacancy search — Zimbabwe
- Indexed vacancy search — Botswana

To activate them:

1. Create a Brave Search API subscription and API key from the official dashboard: https://api.search.brave.com/
2. On the Oracle JobBoard host, add `BRAVE_SEARCH_API_KEY` to the existing JobBoard `.env` file. Keep it server-side; never add it to frontend variables, GitHub, or browser code.
3. Deploy the updated API and worker using the repository's established JobBoard deployment procedure. The deployment must run Alembic migrations before starting the new application code.
4. Open the authenticated operations console, confirm both indexed-search source records exist, and enable them.
5. Visit `https://jobboard.co.zw/#/intel`, sign in with the authorised JobBoard account, and save the discovery profile.

Brave Search Web API endpoint: `https://api.search.brave.com/res/v1/web/search`. The connector sends the key in the `X-Subscription-Token` header, limits each scan to six configured queries, and requests up to 20 results per query. The Celery scheduler observes each source's scan interval.

## Security and privacy

- The dashboard APIs require the existing reviewer/admin authentication.
- Preferences and save/dismiss actions are account-scoped.
- The API key is read only from server environment configuration.
- Search-result snippets are treated as untrusted data and are not executed as instructions.
- Every result retains its original URL and source attribution.
- Scam indicators and expired deadlines lower relevance; they do not replace human judgement.
- No TikTok account credentials, session cookies, private feed data, or video downloads are collected.

## Production rollout

Apply migrations `0003_intel_preferences`, `0004_intel_actions` and `0005_seed_radar_search_sources` through the normal deployment process. Do not drop or recreate PostgreSQL volumes. The two seeded search sources remain disabled until the API key is configured and an administrator enables them.

## Known boundaries

The existing deterministic extractor is a first-pass classifier. Search snippets may omit salary, deadline, employer or application instructions; those fields remain unknown until corroborated from the original employer source. TikTok video discovery depends on what the licensed search index returns. For broader social coverage, pursue an approved TikTok API or a social-listening provider with explicit TikTok coverage and terms permitting this use.
