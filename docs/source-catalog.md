# JobBoard Botswana source catalogue

This is an operator's discovery register, not an authorisation list. Every candidate remains disabled until its access method, terms, rate limits, attribution requirements and permission basis have been checked and recorded in the admin source registry.

## Official and employer-owned sources

| Candidate | Official entry point | Proposed access method | Current status | Notes |
|---|---|---|---|---|
| Government of Botswana Careers | https://gov.bw/careers | Employer-approved feed/API or approved page integration | Pending permission and technical review | Ministry selector is present. The public page currently reports no opportunities in the latest indexed view. |
| Botswana Labour Market Observatory (HRDC) | https://botswanalmo.org.bw/ | Request HRDC integration, feed or data-sharing permission | Pending permission and technical review | Official employment exchange connects employers and jobseekers. Do not automate account-only workflows. |
| Botswana Medicines Regulatory Authority (BoMRA) | https://www.bomra.co.bw/jobs/ | Verify and use the RSS feed explicitly linked from the vacancies page, subject to its terms | Feed endpoint and terms need verification | The vacancies page exposes an RSS option. Confirm the exact feed URL and permitted polling frequency before registering it. |
| Statistics Botswana | https://www.statsbots.org.bw/vacancies | Official vacancy page and public advert/PDF links, subject to site terms | Pending permission and technical review | Public vacancy notices can be PDF documents; any future PDF connector must preserve the original notice and closing date. |
| Bank of Botswana | https://www.bankofbotswana.bw/careers | Direct Hire public careers portal; request feed/API or employer permission | Pending permission and technical review | The Bank links applicants to its Direct Hire recruitment portal. Do not reverse engineer private endpoints or interact with applicant accounts. |
| Botswana Unified Revenue Service (BURS) | https://www.burs.org.bw/ | Official careers/vacancy notices and downloadable circulars, subject to site terms | Pending permission and technical review | Prefer original circulars and employer application instructions. |
| UNICEF Botswana | https://www.unicef.org/botswana/work-us | Official employer careers link or approved API/feed | Pending permission and technical review | Preserve the official application destination and international eligibility criteria. |
| Botswana Ash (Botash) | https://www.botash.bw/ | Official careers page / authorised Direct Hire portal | Pending permission and technical review | Botash warns about fraudulent job offers and states that legitimate openings are on its official site, its careers portal and mainstream print media. It says it does not advertise vacancies on social media. |

## Independent job boards and recruitment platforms

These are useful discovery candidates, but their public availability does not by itself grant permission to crawl, republish or reuse their listings.

| Candidate | Website | Proposed access method | Current status |
|---|---|---|---|
| Sky Jobs | https://skyjobs.co.bw/ | Partnership, feed or written permission | Permission required |
| Botswana Jobs | https://botswanajobs.co.bw/ | Partnership, feed or written permission | Permission required |
| Jobs Botswana | https://jobsbotswana.info/ | Partnership, feed or written permission | Permission required |
| Botswajob | https://www.botswajob.com/ | Partnership, feed or written permission | Permission required |
| Freedom77 Engagement Hub | https://jobs.freedom77.org/ | Recruitment partner feed or written permission | Permission required |
| Tesha | https://tesha.online/ | Partnership, feed or written permission | Permission required |

## Onboarding checklist

Before adding a source in the JobBoard admin console:

1. Confirm the source owner and the exact canonical vacancy/feed URL.
2. Read the site's terms, robots policy and any feed/API licence. A public page or RSS icon is not, by itself, blanket permission to republish.
3. Obtain written permission or document the explicit terms that allow the intended automated access and display.
4. Record the permission basis, contact, attribution requirements, rate limit and review date in `permission_notes`.
5. Prefer official RSS/Atom feeds and documented APIs. Never bypass logins, CAPTCHAs, paywalls, rate limits or platform access controls.
6. Register sources disabled first. Enable only after the permission notes and endpoint have been reviewed by an administrator.
7. Keep the original employer/application URL visible and route all newly discovered vacancies through human moderation.
8. Re-check source terms periodically and disable a source immediately if permission is withdrawn or access becomes restricted.

## Social platform policy

Facebook, TikTok and other social networks are not approved collection sources in this release. JobBoard must use official APIs or a written partner arrangement that authorises the exact data and display use. Do not scrape logged-in feeds, private groups, personal profiles, messages or content behind access controls. Where a platform post links to an employer's official public advert, assess that destination independently.

## Initial rollout recommendation

Start with employer-owned sources and public official notices. First request integration details from HRDC/LMO and confirm the exact BoMRA RSS endpoint and terms. In parallel, contact the independent job boards for syndication partnerships. Do not seed unverified feed URLs or enable any candidate automatically.
