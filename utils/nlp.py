"""Rule-based resume analysis. Pure Python (no Django imports) so it is easy to unit test."""
import re
from collections import Counter

from .skills_data import DOMAIN_SKILLS, ROLE_SKILLS, SOFT_SKILLS, STOPWORDS, TECH_SKILLS

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s-]?)?\d{10}|\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}")
DEGREE_RE = re.compile(
    r"\b(b\.?\s?tech|b\.?\s?e\.?|m\.?\s?tech|b\.?\s?sc|m\.?\s?sc|bca|mca|mba|b\.?\s?com|m\.?\s?com|ph\.?d|"
    r"bachelor(?:'s)?|master(?:'s)?|diploma|intermediate|higher secondary|ssc|hsc)\b", re.I)
YEARS_RE = re.compile(r"(\d{1,2})\+?\s*(?:years?|yrs?)\b", re.I)
DATE_RANGE_RE = re.compile(
    r"((?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*\d{4}|\d{4})\s*[-–to]+\s*"
    r"((?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*\d{4}|\d{4}|present|current)", re.I)


def clean_text(text):
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _find(vocab, text):
    low = text.lower()
    found = []
    for s in vocab:
        if re.search(r"(?<![\w+#.])" + re.escape(s) + r"(?![\w+#])", low):
            found.append(s)
    return found


def extract_skills(text):
    return {"technical": _find(TECH_SKILLS, text), "soft": _find(SOFT_SKILLS, text)}


def extract_education(text):
    out = []
    for line in text.splitlines():
        if DEGREE_RE.search(line) and 5 < len(line.strip()) < 200:
            out.append(line.strip())
    return list(dict.fromkeys(out))[:6]


def extract_experience(text):
    out = []
    for m in YEARS_RE.finditer(text):
        start = text.rfind("\n", 0, m.start()) + 1
        end = text.find("\n", m.end())
        line = text[start: end if end != -1 else len(text)].strip()
        if "experience" in line.lower():
            out.append(line[:160])
    for line in text.splitlines():
        if DATE_RANGE_RE.search(line) and len(line.strip()) < 200:
            out.append(line.strip())
    return list(dict.fromkeys(out))[:8]


def extract_keywords(text, top_n=15):
    words = re.findall(r"[a-zA-Z][a-zA-Z+#.]{2,}", text.lower())
    counts = Counter(w for w in words if w not in STOPWORDS)
    return [w for w, _ in counts.most_common(top_n)]


def recommend_roles(tech_skills, top_n=3):
    have = set(tech_skills)
    if have & {"mysql", "postgresql", "sqlite"}:
        have.add("sql")  # a concrete SQL database implies SQL
    roles = []
    for role, req in ROLE_SKILLS.items():
        hit = [s for s in req if s in have]
        if len(hit) >= 2:
            roles.append({"role": role, "match": round(100 * len(hit) / len(req)),
                          "matching": hit, "missing": [s for s in req if s not in have]})
    return sorted(roles, key=lambda r: -r["match"])[:top_n]


def recommend_domains(tech_skills, top_n=4):
    have = set(tech_skills)
    if have & {"mysql", "postgresql", "sqlite"}:
        have.add("sql")
    domains = []
    for domain, relevant_skills in DOMAIN_SKILLS.items():
        matching = [skill for skill in relevant_skills if skill in have]
        if len(matching) >= 2:
            domains.append({
                "domain": domain,
                "match": round(100 * len(matching) / len(relevant_skills)),
                "matching": matching,
            })
    return sorted(domains, key=lambda item: (-item["match"], item["domain"]))[:top_n]


def score_resume(text, skills, education, experience):
    """Heuristic completeness score 0-100. An estimate, not a measure of job suitability."""
    words = len(text.split())
    s = min(len(skills["technical"]), 15) / 15 * 35
    s += min(len(skills["soft"]), 4) / 4 * 5
    s += 15 if education else 0
    s += 15 if experience else 0
    s += 5 if EMAIL_RE.search(text) else 0
    s += 5 if PHONE_RE.search(text) else 0
    low = text.lower()
    s += sum(5 for k in ("project", "certification", "summary|objective") if re.search(k, low))
    s += 5 if 200 <= words <= 1200 else 0
    return round(min(s, 100), 1)


def build_suggestions(text, skills, education, experience, roles):
    tips, low, words = [], text.lower(), len(text.split())
    if len(skills["technical"]) < 8:
        tips.append("List more technical skills (aim for 8+) in a dedicated Skills section.")
    if not skills["soft"]:
        tips.append("Show soft skills (teamwork, communication) through concrete achievements.")
    if not education:
        tips.append("Add a clear Education section with degree, institution and year.")
    if not experience:
        tips.append("Add work experience or internships with dates and responsibilities.")
    if "project" not in low:
        tips.append("Add a Projects section with technologies used and outcomes.")
    if "certification" not in low:
        tips.append("Include relevant certifications or online courses.")
    if not EMAIL_RE.search(text) or not PHONE_RE.search(text):
        tips.append("Make sure your email and phone number are present and machine-readable.")
    if not re.search(r"\d+\s*%|\d+\s*(users|clients|projects)", low):
        tips.append("Quantify achievements (e.g. 'reduced load time by 30%').")
    if words < 200:
        tips.append("Your resume looks short; expand on responsibilities and results.")
    elif words > 1200:
        tips.append("Your resume is long; keep it to 1-2 pages.")
    if roles and roles[0]["missing"]:
        tips.append(f"For {roles[0]['role']} roles, consider learning: {', '.join(roles[0]['missing'][:4])}.")
    return tips


def analyze(text):
    text = clean_text(text)
    skills = extract_skills(text)
    edu, exp = extract_education(text), extract_experience(text)
    roles = recommend_roles(skills["technical"])
    domains = recommend_domains(skills["technical"])
    return {
        "text": text, "skills": skills, "education": edu, "experience": exp,
        "keywords": extract_keywords(text), "recommended_roles": roles, "recommended_domains": domains,
        "score": score_resume(text, skills, edu, exp),
        "suggestions": build_suggestions(text, skills, edu, exp, roles),
    }
