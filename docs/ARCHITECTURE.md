# Cypher Jobs Intelligence — Production Architecture

## Scope
Botswana only at launch. The platform aggregates vacancy adverts and sends candidates to the original employer/recruiter application channel. It does not impersonate employers or guarantee that a job is genuine.

## Services
1. Web frontend: React/Vite/TypeScript; public search and protected admin interface. Static build deployed independently.
2. API: FastAPI; public search, admin endpoints, source registry, moderation and alert subscriptions.
3. Collector workers: Celery workers with source-specific adapters. Every adapter documents its access method, rate limits, allowed fields, attribution and retention.
4. Scheduler: Celery Beat queues scans based on source-specific schedules.
5. Processing: canonicalise source record, extract fields, classify sector/location, detect duplicates, estimate expiry and assign review/risk flags.
6. PostgreSQL: canonical records, raw source metadata, users, source configuration, review decisions and audit trail.
7. Redis: Celery broker/cache, never the system of record.
8. Observability: structured logs, health probes, task metrics, source freshness and alerting.

## Data flow
Source registry -> scheduled adapter -> fetch record -> store provenance -> extract/normalise -> deduplicate -> risk checks -> moderation queue -> publish -> search/index -> alerts.

## Core entities
- Source: name, type, base URL, access method, permission notes, enabled state, scan interval, last success.
- SourceItem: source ID, external ID, canonical URL, observed/published timestamps, raw text, content hash, media reference, fetch status.
- Job: title, employer, description, category, location, employment type, salary range, deadline, application URL/email, first seen, last seen, expiry state, publication state.
- JobSource: provenance mapping between canonical job and source items.
- Employer: name, website, contact domain, verification status and evidence.
- Review: reviewer, decision, reason and timestamps.
- User/Alert: candidate preferences and notification consent.
- AuditEvent: actor, action, object, timestamp and safe metadata.

## Publication lifecycle
discovered -> extracted -> needs_review -> approved -> published -> expired/withdrawn/rejected.
Automatic publication is disabled initially. Approved jobs only appear publicly until source precision is measured.

## Deduplication
Use exact canonical URL/hash first, then fuzzy matching over title, employer, location, deadline and description similarity. Preserve every source reference. Human review resolves uncertain matches.

## Trust and safety
- Display original source, original date when available, last checked time and application destination.
- Distinguish employer verification from extraction confidence.
- Flag upfront fees, unusual personal-data requests, mismatched domains and unverifiable contacts.
- Automated checks never guarantee a listing is safe.
- Provide report-listing and takedown workflows.
- Do not collect candidate CVs or sensitive personal data in the initial release.

## Deployment
Static frontend on GitHub Pages; backend VPS behind Nginx; API, workers, scheduler, PostgreSQL and Redis on a private Docker network. Do not expose PostgreSQL or Redis publicly. TLS at Nginx, secrets via environment/secret files, daily encrypted backups, restore drills and log rotation.

## Release sequence
1. Foundation and health checks.
2. Database schema/migrations, admin authentication and RBAC.
3. Source registry and compliant website/RSS adapters.
4. Extraction, normalisation and duplicate detection.
5. Moderation console and public search.
6. Email alerts, then opt-in WhatsApp.
7. Social connectors only where documented access and terms permit.
