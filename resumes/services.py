from django.db import transaction

from utils.nlp import analyze
from utils.pdf_extractor import extract_text_from_pdf
from .models import ExtractedSkill, ResumeAnalysis


@transaction.atomic
def analyze_resume(resume):
    """Extract text from the stored PDF, run NLP, and persist the analysis."""
    resume.file.open("rb")
    try:
        raw = extract_text_from_pdf(resume.file)
    finally:
        resume.file.close()
    r = analyze(raw)
    resume.extracted_text = r["text"]
    resume.save(update_fields=["extracted_text"])
    analysis = ResumeAnalysis.objects.create(
        resume=resume, score=r["score"], education=r["education"], experience=r["experience"],
        keywords=r["keywords"], suggestions=r["suggestions"], recommended_roles=r["recommended_roles"],
        recommended_domains=r["recommended_domains"])
    ExtractedSkill.objects.bulk_create(
        [ExtractedSkill(analysis=analysis, name=n, kind="technical") for n in r["skills"]["technical"]] +
        [ExtractedSkill(analysis=analysis, name=n, kind="soft") for n in r["skills"]["soft"]])
    return analysis
