import re
from datetime import datetime, timezone
from app.services.normalizer import normalise_text

MARKET_TERMS = {
 "Botswana": {"botswana","gaborone","francistown","maun","kasane","palapye","selebi-phikwe","serowe","lobatse","molepolole","kanye","ramotswa","tshabong","ghanzi","letlhakane","jwaneng","orapa","tlokweng","mogoditshane","mochudi","bobonong","tutume","mahalapye","mmadinare","shakawe","hukuntsi","gumare","sowa town","bwp","pula"},
 "Zimbabwe": {"zimbabwe","harare","bulawayo","mutare","gweru","kwekwe","masvingo","chinhoyi","bindura","marondera","victoria falls","vic falls","kadoma","hwange","beitbridge","chitungwiza","z $","zwl","usd"},
}
LOCATIONS = {
 "Botswana": ["Gaborone","Francistown","Maun","Kasane","Palapye","Selebi-Phikwe","Serowe","Lobatse","Molepolole","Kanye","Ramotswa","Tshabong","Ghanzi","Letlhakane","Jwaneng","Orapa","Tlokweng","Mogoditshane","Mochudi","Bobonong","Tutume","Mahalapye","Mmadinare","Shakawe","Hukuntsi","Gumare","Sowa Town"],
 "Zimbabwe": ["Harare","Bulawayo","Mutare","Gweru","Kwekwe","Masvingo","Chinhoyi","Bindura","Marondera","Victoria Falls","Kadoma","Hwange","Beitbridge","Chitungwiza","Norton","Chegutu","Zvishavane","Redcliff","Rusape","Kariba"],
}
CATEGORY_TERMS = {"Technology":("software","developer","programmer","IT ","cyber","network","data analyst","systems","python","javascript","java","api","web development"),"IT Support":("help desk","helpdesk","service desk","technical support","desktop support","IT support"),"Cybersecurity":("cybersecurity","cyber security","security analyst","soc analyst","penetration test","information security"),"Networking":("network engineer","network administrator","networking","cisco","routing","switching"),"Graduate Trainee":("graduate trainee","graduate programme","graduate program","management trainee"),"Internship":("internship","intern","industrial attachment","work placement"),"Finance":("accountant","finance","bank","auditor","bookkeeper","bursar"),"Healthcare":("nurse","doctor","medical","clinic","pharmacist","health"),"Education":("teacher","lecturer","school","education","tutor"),"Engineering":("engineer","mining","electrician","mechanic","technician","construction"),"Hospitality":("hotel","chef","waiter","tourism","hospitality","lodge"),"Government":("government","public service","council","ministry","parastatal")}

def extract_job(title: str, body: str, source_url: str, market: str = "Botswana") -> dict | None:
 title=normalise_text(title); body=normalise_text(re.sub(r"<[^>]+>"," ",body or "")); combined=f"{title} {body}".casefold()
 clean_body=re.sub(r"\s*Search query:.*$", "", body, flags=re.I).strip()
 remote_terms = ("remote", "work from home", "work remotely", "anywhere in the world", "distributed team")
 remote_role = any(term in combined for term in remote_terms)
 tech_terms = ("software", "developer", "programmer", "python", "javascript", "cyber", "network", "IT support", "systems", "cloud", "devops", "data engineer")
 remote_tech = remote_role and any(term.casefold() in combined for term in tech_terms)
 if not any(term in combined for term in MARKET_TERMS.get(market,set())) and not remote_tech: return None
 category="Other"
 for label,terms in CATEGORY_TERMS.items():
  if any(term.casefold() in combined for term in terms): category=label; break
 location="Remote" if remote_tech else market
 for place in LOCATIONS.get(market,[]):
  if place.casefold() in combined: location=place; break
 employment_type="Not specified"
 for term,label in (("intern","Internship"),("attachment","Attachment"),("part-time","Part-time"),("contract","Contract"),("temporary","Temporary"),("full-time","Full-time"),("permanent","Permanent")):
  if term in combined: employment_type=label; break
 risk_terms=("application fee","processing fee","pay to apply","registration fee","send money","whatsapp only")
 risk_level="elevated" if any(term in combined for term in risk_terms) else "unknown"
 email_match=re.search(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}",clean_body,re.I); deadline=None
 date_match=re.search(r"(?:deadline|closing date|applications close)\s*[:\-]?\s*(\d{1,2}[ /-][A-Za-z0-9]{3,9}[ /-]\d{2,4})",clean_body,re.I)
 if date_match:
  for fmt in ("%d %B %Y","%d %b %Y","%d-%m-%Y","%d/%m/%Y"):
   try: deadline=datetime.strptime(date_match.group(1),fmt).replace(tzinfo=timezone.utc); break
   except ValueError: pass
 return {"title":title[:500],"description":clean_body[:12000],"category":category,"location":location,"employment_type":employment_type,"application_url":source_url,"application_email":email_match.group(0) if email_match else None,"deadline_at":deadline,"risk_level":risk_level,"extraction_confidence":70 if location not in {market, "Remote"} else 55}
