from django.db.models import Q
from django import forms
from django.core.exceptions import ValidationError


def _salary_value(value):
    if not value:
        return None
    try:
        return forms.DecimalField(max_digits=7, decimal_places=2, min_value=0).clean(value)
    except ValidationError:
        return None


def filter_jobs(qs, p):
    """Apply GET-style filters: q, location, level, type, skill, salary_min, salary_max."""
    if p.get("q"):
        qs = qs.filter(Q(title__icontains=p["q"]) | Q(description__icontains=p["q"]) | Q(company__name__icontains=p["q"]))
    if p.get("location"):
        qs = qs.filter(location__icontains=p["location"])
    if p.get("level"):
        qs = qs.filter(experience_level=p["level"])
    if p.get("type"):
        qs = qs.filter(employment_type=p["type"])
    if p.get("skill"):
        qs = qs.filter(skills__name__icontains=p["skill"])
    salary_min = _salary_value(p.get("salary_min"))
    salary_max = _salary_value(p.get("salary_max"))
    if salary_min is not None:
        qs = qs.filter(salary_max__gte=salary_min)
    if salary_max is not None:
        qs = qs.filter(salary_min__lte=salary_max)
    return qs.distinct()
