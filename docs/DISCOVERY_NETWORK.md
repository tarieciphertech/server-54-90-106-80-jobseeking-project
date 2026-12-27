# JobBoard Discovery Network

## Initial markets
Zimbabwe and Botswana.

## Supported in this release
- RSS/Atom feeds where publisher terms and documented permission permit automated retrieval.
- Single-page HTTPS public-web collection after a robots.txt check. Redirects are not followed; non-public IP destinations are rejected; response size and timeout are bounded.
- Market-specific extraction for Zimbabwe and Botswana. All extracted vacancies remain drafts until human approval.

## Social channels
TikTok, Facebook and Instagram source profiles can be registered with market, platform and hashtag/search terms. They remain disabled until official/authorised API access and server-side credentials are configured. This release intentionally does not scrape logged-in pages, evade bot controls, reuse session cookies or bypass platform restrictions. A publicly viewable post is not by itself permission for automated collection.

## Admin workflow
1. Register source URL, market, platform, search terms/hashtags, scan interval and written permission basis.
2. Source is created disabled.
3. Admin enables RSS or public-web sources. Social API profiles stay disabled pending platform approval and credentials.
4. Celery Beat checks due sources every five minutes; per-source minimum interval is one hour.
5. Extracted items become review drafts. No automated publication.
6. Duplicate source entries are suppressed by source/external ID and duplicate vacancy drafts are linked.

## Social activation checklist
- Confirm platform developer/app approval and allowed use case.
- Store OAuth/API credentials as server secrets, never in source records or frontend code.
- Implement each provider connector against its current official API and approved discovery endpoints.
- Respect scopes, rate limits, retention, attribution and takedown requirements.
- Preserve original post URLs and keep every discovery in the human review queue.

## Limits
The public-web connector processes a single explicitly registered page; it is not a general web crawler and does not crawl arbitrary links. Platform hashtag search is not active until authorised API integrations are configured.
