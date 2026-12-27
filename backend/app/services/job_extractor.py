import re
from datetime import datetime, timezone
from app.services.normalizer import normalise_text

BOTSWANA_TERMS = {
    "botswana", "gaborone", "francistown", "maun", "kasane", "palapye",
    "selebi-phikwe", "serowe", "lobatse", "molepolole", "kanye",
    "ramotswa", "tshabong", "ghanzi", "letlhakane", "jwaneng", "o rapa", "orapa",
    "tlokweng", "mogoditshane", "mochudi", "bobonong", "tutume", "mahalapye",
    "mmadinare", "shakawe", "hukuntsi", "gumare", "sowa town",
    "bwp", "pula",
}
LOCATIONS = [
    "Gaborone", "Francistown", "Maun", "Kasane", "Palapye",
    "Selebi-Phikwe", "Serowe", "Lobatse", "Molepolole", "Kanye",
    "Ramotswa", "Tshabong", "Ghanzi", "Letlhakane", "Jwaneng", "Orapa",
    "Tlokweng", "Mogoditshane", "Mochudi", "Bobonong", "Tutume", "Mahalapye",
    "Mmadinare", "Shakawe", "Hukuntsi", "Gumare", "Sowa Town",
]
CATEGORY_TERMS = {
    "Technology": ("software", "developer", "IT ", "cyber", "network", "data analyst", "systems"),
    "Finance": ("accountant", "finance", "bank", "auditor", "bookkeeper", "bursar"),
    "Healthcare": ("nurse", "doctor", "medical", "clinic", "pharmacist", "health"),
    "Education": ("teacher", "lecturer", "school", "education", "tutor"),
    "Engineering": ("engineer", "mining", "electrician", "mechanic", "technician", "construction"),
    "Hospitality": ("hotel", "chef", "waiter", "tourism", "hospitality", "lodge"),
    "Government": ("government", "public service", "council", "ministry", "parastatal"),
}


def extract_job(title: str, body: str, source_url: str) -> dict | None:
    title = normalise_text(title)
    body = normalise_text(re.sub(r"<[^>]+>", " ", body or ""))
    combined = f"{title} {body}".casefold()
    if not any(term in combined for term in BOTSWANA_TERMS):
        return None

    category = "Other"
    for label, terms in CATEGORY_TERMS.items():
        if any(term.casefold() in combined for term in terms):
            category = label
            break

    location = "Botswana"
    for place in LOCATIONS:
        if place.casefold() in combined:
            location = place
            break

    employment_type = "Not specified"
    for term, label in (("intern", "Internship"), ("attachment", "Attachment"), ("part-time", "Part-time"), ("contract", "Contract"), ("temporary", "Temporary"), ("full-time", "Full-time"), ("permanent", "Permanent")):
        if term in combined:
            employment_type = label
            break

    risk_terms = ("application fee", "processing fee", "pay to apply", "registration fee", "send money", "whatsapp only")
    risk_level = "elevated" if any(term in combined for term in risk_terms) else "unknown"
    email_match = re.search(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", body, re.I)
    deadline = None
    date_match = re.search(r"(?:deadline|closing date|applications close)\s*[:\-]?\s*(\d{1,2}[ /-][A-Za-z0-9]{3,9}[ /-]\d{2,4})", body, re.I)
    if date_match:
        for fmt in ("%d %B %Y", "%d %b %Y", "%d-%m-%Y", "%d/%m/%Y"):
            try:
                deadline = datetime.strptime(date_match.group(1), fmt).replace(tzinfo=timezone.utc)
                break
            except ValueError:
                pass

    return {
        "title": title[:500],
        "description": body[:12000],
        "category": category,
        "location": location,
        "employment_type": employment_type,
        "application_url": source_url,
        "application_email": email_match.group(0) if email_match else None,
        "deadline_at": deadline,
        "risk_level": risk_level,
        "extraction_confidence": 55 if location != "Botswana" else 40,
    }
