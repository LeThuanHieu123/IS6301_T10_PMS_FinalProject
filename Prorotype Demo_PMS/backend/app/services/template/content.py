"""Content of a template bản gốc as one dict (design 02 §3): KRA, KPI, two-tier weights, KPI attributes and the
10-level rubric of each KPI. Built from the tables while Corporate HR edits (Draft / Revoked); frozen into
template_version.content at each publish and never changed. Numbers are kept as text so nothing is rounded.

    {template_code, template_name, description, version, designation_codes: [...], applicable_campus_codes: [...],
     rubric_status, rubric: [{level_code, enabled, range_from, range_to, description, ...}]   # rubric chung (CR-011), in %
     kras: [{kra_code, kra_name, kra_status, kra_weight, sort_order,
             kpis: [{kpi_code, kpi_name, description, kpi_status, unit, progress_type, direction, cumulative, target, auto_rating,
                     data_source, weight_in_kra, effective_weight, rubric_status,
                     rubric: [{level_code, enabled, range_from, range_to, description, is_default_range, is_default_desc}]}]}]}
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.library_tables import Kpi, Kra
from app.data.template_tables import (
    Template,
    TemplateApplicableCampus,
    TemplateDesignation,
    TemplateKpiLine,
    TemplateKraLine,
    TemplateRubricLine,
    TemplateVersion,
)
from app.services.template.rubric import LEVELS, lines_of


def _s(v) -> str | None:
    return None if v is None else str(v)


def designation_codes(db: Session, code: str) -> list[str]:
    q = select(TemplateDesignation.designation_code).where(TemplateDesignation.template_code == code)
    return sorted(db.scalars(q))


def applicable_campus_codes(db: Session, code: str) -> list[str]:
    """Cơ sở áp dụng (v18, BR-38.9) as the tables hold it now; the published one is in template_version.content."""
    q = select(TemplateApplicableCampus.org_code).where(TemplateApplicableCampus.template_code == code)
    return sorted(db.scalars(q))


def kra_lines(db: Session, code: str) -> list[TemplateKraLine]:
    q = select(TemplateKraLine).where(TemplateKraLine.template_code == code)
    return list(db.scalars(q.order_by(TemplateKraLine.sort_order, TemplateKraLine.id)))


def kpi_lines(db: Session, code: str) -> list[TemplateKpiLine]:
    q = select(TemplateKpiLine).where(TemplateKpiLine.template_code == code)
    return list(db.scalars(q.order_by(TemplateKpiLine.id)))


def _levels(rows) -> list[dict]:
    return [{'level_code': x.level_code, 'enabled': x.enabled, 'range_from': _s(x.range_from), 'range_to': _s(x.range_to),
             'description': x.description, 'is_default_range': x.is_default_range, 'is_default_desc': x.is_default_desc} for x in rows]


def _kpi(db: Session, line: TemplateKpiLine) -> dict:
    k = db.get(Kpi, line.kpi_code)
    rubric = _levels(lines_of(db, line.template_code, line.kpi_code))
    return {'kpi_code': k.kpi_code, 'kpi_name': k.kpi_name, 'description': k.description, 'kpi_status': k.status, 'unit': k.unit,
            'progress_type': k.progress_type, 'direction': k.direction, 'cumulative': k.cumulative,
            'target': _s(line.target), 'auto_rating': line.auto_rating, 'data_source': k.data_source,
            'weight_in_kra': _s(line.weight_in_kra), 'effective_weight': _s(line.effective_weight),
            'rubric_status': line.rubric_status, 'rubric': rubric}


def build(db: Session, t: Template) -> dict:
    lines = kpi_lines(db, t.template_code)
    kras = []
    for kl in kra_lines(db, t.template_code):
        kra = db.get(Kra, kl.kra_code)
        kras.append({'kra_code': kl.kra_code, 'kra_name': kra.kra_name, 'kra_status': kra.status, 'kra_weight': _s(kl.kra_weight),
                     'sort_order': kl.sort_order, 'kpis': [_kpi(db, p) for p in lines if p.kra_code == kl.kra_code]})
    q = select(TemplateRubricLine).where(TemplateRubricLine.template_code == t.template_code)
    chung = sorted(db.scalars(q), key=lambda x: LEVELS.index(x.level_code))
    return {'template_code': t.template_code, 'template_name': t.template_name, 'description': t.description, 'version': t.version,
            'designation_codes': designation_codes(db, t.template_code), 'applicable_campus_codes': applicable_campus_codes(db, t.template_code),
            'rubric_status': t.rubric_status,
            'rubric': _levels(chung), 'kras': kras}


def versions(db: Session, code: str) -> list[TemplateVersion]:
    q = select(TemplateVersion).where(TemplateVersion.template_code == code).order_by(TemplateVersion.version)
    return list(db.scalars(q))


def latest(db: Session, code: str) -> TemplateVersion | None:
    vs = versions(db, code)
    return vs[-1] if vs else None
