# Source Connector Policy

Every source needs a documented access basis before it is enabled.

## Allowed patterns
- Official APIs with granted scopes and approved use cases.
- RSS/Atom feeds and public feeds whose terms allow automated retrieval.
- Public careers/vacancy pages where robots.txt, terms and applicable law permit crawling.
- Employer/recruiter submissions and authorised partner feeds.
- Public Telegram channels accessed through permitted API use and channel rules.

## Restricted sources
Facebook, TikTok and LinkedIn are not unrestricted scraping targets. Use official APIs, approved access, authorised partner feeds or direct submissions. Do not automate logged-in user sessions, scrape private groups, evade bot detection, bypass CAPTCHAs or circumvent rate limits.

## Connector checklist
Each adapter documents source owner and URL; access method and permission review date; allowed fields/media; user-agent/contact; rate limit, timeout and retry policy; attribution/canonical URL; retention/deletion process; health and freshness metrics.

A source with unclear permissions stays disabled pending review.
