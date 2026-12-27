from datetime import datetime, timezone
import re

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import require_reviewer
from app.models import IntelAction, IntelPreference, Job, JobSource, Source, SourceItem, User
from app.schemas import IntelOpportunityOut, IntelPreferencesIn, IntelPreferencesOut

router = APIRouter(prefix="/intel", tags=["private vacancy radar"])

DEFAULT_MARKETS = ["Zimbabwe", "Botswana"]
DEFAULT_CATEGORIES = [
    "Software development", "IT support", "Cybersecurity", "Networking",
    "Remote tech jobs", "Graduate trainee programmes", "Internships",
    "Any job opportunity",
]

CATEGORY_TERMS = {
    "Software development": ("software", "developer", "programmer", "python", "javascript", "java", "typescript", "backend", "frontend", "full stack", "api", "web developer"),
    "IT support": ("it support", "help desk", "helpdesk", "service desk", "desktop support", "systems support", "technical support", "it technician"),
    "Cybersecurity": ("cybersecurity", "cyber security", "security analyst", "soc analyst", "penetration test", "infosec", "information security"),
    "Networking": ("network engineer", "network administrator", "networking", "cisco", "routing", "switching", "infrastructure engineer"),
    "Remote tech jobs": ("remote", "work from home", "work remotely", "anywhere", "distributed team"),
    "Graduate trainee programmes": ("graduate trainee", "graduate program", "graduate programme", "management trainee", "trainee programme", "trainee program"),
    "Internships": ("internship", "intern", "industrial attachment", "work placement", "student attachment"),
}
MARKET_TERMS = {
    "Zimbabwe": ("zimbabwe", "harare", "bulawayo", "mutare", "gweru", "kwekwe", "masvingo", "chinhoyi", "bindura", "marondera", "victoria falls", "kadoma", "hwange", "beitbridge", "chitungwiza"),
    "Botswana": ("botswana", "gaborone", "francistown", "maun", "kasane", "palapye", "selebi-phikwe", "serowe", "lobatse", "molepolole", "kanye", "jwaneng", "orapa", "tlokweng", "mogoditshane", "mahalapye"),
}


def _score(job: Job, source_market: str | None, markets: list[str], categories: list[str], keywords: str):
    text = f"{job.title} {job.description} {job.category} {job.location}".casefold()
    location = (job.location or "").casefold()
    remote_selected = "Remote tech jobs" in categories
    remote = any(term in text for term in CATEGORY_TERMS["Remote tech jobs"])
    market_match = any(
        market.casefold() in location
        or market.casefold() == (source_market or "").casefold()
        or any(term in location for term in MARKET_TERMS[market])
        for market in markets
    )
    if not market_match and not (remote and remote_selected):
        return None

    any_job = "Any job opportunity" in categories
    category_matches = [name for name, terms in CATEGORY_TERMS.items() if name in categories and any(term in text for term in terms)]
    if not any_job and categories and not category_matches:
        return None

    score = 45
    reasons = []
    if market_match:
        reasons.append("Target market")
        score += 15
    if category_matches:
        reasons.append(category_matches[0])
        score += min(24, 12 * len(category_matches))
    if remote and remote_selected:
        reasons.append("Remote-friendly")
        score += 8
    keyword_list = [word.strip().casefold() for word in re.split(r"[,;\n]", keywords) if len(word.strip()) > 1]
    hits = [word for word in keyword_list if word in text]
    if hits:
        reasons.append("Keyword: " + ", ".join(hits[:3]))
        score += min(15, 5 * len(hits))
    if job.extraction_confidence >= 70:
        score += 5
        reasons.append("Strong extraction")
    if job.risk_level == "elevated":
        score -= 25
        reasons.append("Risk flagged")
    if job.deadline_at:
        deadline = job.deadline_at
        if deadline.tzinfo is None:
            deadline = deadline.replace(tzinfo=timezone.utc)
        if deadline < datetime.now(timezone.utc):
            score -= 30
            reasons.append("Deadline may have passed")
    age_days = max(0, (datetime.now(timezone.utc) - (job.first_seen_at.replace(tzinfo=timezone.utc) if job.first_seen_at.tzinfo is None else job.first_seen_at)).days)
    if age_days <= 2:
        score += 8
        reasons.append("Recently discovered")
    elif age_days > 30:
        score -= 10
    return max(0, min(100, score)), reasons


@router.get("/preferences", response_model=IntelPreferencesOut)
def get_preferences(user: User = Depends(require_reviewer), db: Session = Depends(get_db)):
    pref = db.scalar(select(IntelPreference).where(IntelPreference.user_id == user.id))
    if not pref:
        return {"markets": DEFAULT_MARKETS, "categories": DEFAULT_CATEGORIES, "keywords": ""}
    return {"markets": pref.markets, "categories": pref.categories, "keywords": pref.keywords}


@router.put("/preferences", response_model=IntelPreferencesOut)
def save_preferences(payload: IntelPreferencesIn, user: User = Depends(require_reviewer), db: Session = Depends(get_db)):
    pref = db.scalar(select(IntelPreference).where(IntelPreference.user_id == user.id))
    if not pref:
        pref = IntelPreference(user_id=user.id)
        db.add(pref)
    pref.markets = payload.markets
    pref.categories = payload.categories
    pref.keywords = payload.keywords.strip()
    db.commit()
    return {"markets": pref.markets, "categories": pref.categories, "keywords": pref.keywords}


@router.get("/opportunities", response_model=list[IntelOpportunityOut])
def opportunities(
    q: str | None = Query(default=None, max_length=160),
    limit: int = Query(default=200, ge=1, le=500),
    user: User = Depends(require_reviewer),
    db: Session = Depends(get_db),
):
    pref = db.scalar(select(IntelPreference).where(IntelPreference.user_id == user.id))
    markets = pref.markets if pref else DEFAULT_MARKETS
    categories = pref.categories if pref else DEFAULT_CATEGORIES
    keywords = pref.keywords if pref else ""
    actions = db.scalars(select(IntelAction).where(IntelAction.user_id == user.id)).all()
    action_map = {action.job_id: action.action for action in actions}
    query = (
        select(Job, Source.name, Source.market, SourceItem.canonical_url)
        .outerjoin(JobSource, JobSource.job_id == Job.id)
        .outerjoin(SourceItem, SourceItem.id == JobSource.source_item_id)
        .outerjoin(Source, Source.id == SourceItem.source_id)
        .where(Job.publication_status.notin_(["rejected", "expired"]))
        .order_by(Job.first_seen_at.desc())
        .limit(1500)
    )
    if q:
        pattern = f"%{q.strip()}%"
        query = query.where(or_(Job.title.ilike(pattern), Job.description.ilike(pattern), Job.category.ilike(pattern), Job.location.ilike(pattern)))
    rows = db.execute(query).all()
    best = {}
    for job, source_name, source_market, source_url in rows:
        scored = _score(job, source_market, markets, categories, keywords)
        if scored is None:
            continue
        score, reasons = scored
        existing = best.get(job.id)
        if existing and existing["relevance_score"] >= score:
            continue
        best[job.id] = {
            "id": job.id, "title": job.title, "description": job.description,
            "category": job.category, "location": job.location,
            "employment_type": job.employment_type, "salary_text": job.salary_text,
            "application_url": job.application_url, "deadline_at": job.deadline_at,
            "first_seen_at": job.first_seen_at, "publication_status": job.publication_status,
            "risk_level": job.risk_level, "extraction_confidence": job.extraction_confidence,
            "source_name": source_name, "source_url": source_url or job.application_url,
            "relevance_score": score, "match_reasons": reasons, "saved": action_map.get(job.id) == "saved",
        }
    return sorted(best.values(), key=lambda item: (item["relevance_score"], item["first_seen_at"]), reverse=True)[:limit]


@router.put("/jobs/{job_id}/action")
def set_opportunity_action(
    job_id: int,
    payload: dict,
    user: User = Depends(require_reviewer),
    db: Session = Depends(get_db),
):
    action = payload.get("action")
    if action not in {"saved", "dismissed", "clear"}:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Action must be saved, dismissed or clear.")
    job = db.get(Job, job_id)
    if not job:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Opportunity not found.")
    record = db.scalar(select(IntelAction).where(IntelAction.user_id == user.id, IntelAction.job_id == job_id))
    if action == "clear":
        if record:
            db.delete(record)
    elif record:
        record.action = action
    else:
        db.add(IntelAction(user_id=user.id, job_id=job_id, action=action))
    db.commit()
    return {"job_id": job_id, "action": action}
