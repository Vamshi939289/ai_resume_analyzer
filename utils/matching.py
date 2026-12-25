"""Resume-to-job matching: TF-IDF cosine similarity blended with required-skill coverage.

score = 0.6 * skill_coverage + 0.4 * text_similarity   (if the job lists required skills)
score = text_similarity                                  (otherwise)
text_similarity = min(1, cosine / 0.4)  # raw resume-vs-job cosine rarely exceeds ~0.4
The result is an ESTIMATE, not a guarantee of suitability.
"""
import math
import re
from collections import Counter

from .skills_data import STOPWORDS


def _tokens(text):
    return [w for w in re.findall(r"[a-z][a-z+#.]+", text.lower()) if w not in STOPWORDS]


def _py_tfidf_cosine(query, docs):
    toks = [_tokens(t) for t in [query] + docs]
    n = len(toks)
    df = Counter(w for t in toks for w in set(t))
    vecs = []
    for t in toks:
        tf = Counter(t)
        vecs.append({w: (1 + math.log(c)) * (math.log((1 + n) / (1 + df[w])) + 1) for w, c in tf.items()})
    norm = [math.sqrt(sum(v * v for v in vec.values())) or 1.0 for vec in vecs]
    q = vecs[0]
    return [sum(q[w] * v.get(w, 0) for w in q) / (norm[0] * norm[i]) for i, v in enumerate(vecs) if i]


def tfidf_cosine(query, docs):
    """Cosine similarity of `query` against each doc. Uses scikit-learn; pure-Python fallback if missing."""
    if not docs:
        return []
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
    except ImportError:
        return _py_tfidf_cosine(query, docs)
    try:
        m = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True).fit_transform([query] + docs)
    except ValueError:  # empty vocabulary
        return [0.0] * len(docs)
    return [float(x) for x in cosine_similarity(m[0], m[1:])[0]]


def rank(resume_text, resume_skills, jobs):
    """Return [{'job','score','matching','missing'}] sorted by score (desc)."""
    jobs = list(jobs)
    texts = [f"{j.title} {j.title} {j.description} {' '.join(s.name for s in j.skills.all())}" for j in jobs]
    sims = tfidf_cosine(resume_text, texts)
    low, have = resume_text.lower(), {s.lower() for s in resume_skills}
    out = []
    for job, sim in zip(jobs, sims):
        req = [s.name.lower() for s in job.skills.all()]
        hit = [s for s in req if s in have or re.search(r"(?<![\w+#])" + re.escape(s) + r"(?![\w+#])", low)]
        text_part = min(1.0, sim / 0.4)
        score = (0.6 * len(hit) / len(req) + 0.4 * text_part) if req else text_part
        out.append({"job": job, "score": round(100 * score, 1), "matching": hit,
                    "missing": [s for s in req if s not in hit]})
    return sorted(out, key=lambda r: -r["score"])
