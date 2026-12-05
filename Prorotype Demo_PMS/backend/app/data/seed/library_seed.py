"""Seed layer L2 (INC-3, CR-001 row 1), read from spec/raw (the xlsx), never typed by hand:
  - 9 KRA with their Mô tả (sheet KRA, bản 24), 24 KPI (KPI_Library), the 10 levels of Rating_Scale;
  - 9 templates (Template_Library) with their KRA lines (Template_KRA) and KPI lines (Template_KPI), all **Draft**:
    Template_Library publishes them on 05/01/2026, after the demo start (01/01/2026); scenario S-TPL2026 publishes the 8
    through the service, as Corporate HR EMP-004 did;
  - rubric chung of every template (CR-011): Rating_Scale, or the 'Rubric chung TPL-…' rows of Rubric_Custom (TPL-AST);
  - rubric of every KPI line: default = rubric chung of its template (KPI Number: % × target), then the 'KPI …' Global
    rows of Rubric_Custom. The KPI codes listed on a 'Rubric chung' row must be exactly the lines left Default.
    Campus rows of Rubric_Custom (COM-01 of C02, REQ-001) belong to INC-4.
The sheets' own check columns are compared on the way (weights, effective weight, target, rubric status, counts), so a
master data change that breaks them stops the reset instead of loading wrong numbers."""
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.data.library_tables import Kpi, Kra, RatingScale
from app.data.seed.loader import rows
from app.data.stamp_columns import seed_values
from app.data.template_tables import (
    RubricLine,
    Template,
    TemplateApplicableCampus,
    TemplateDesignation,
    TemplateKpiLine,
    TemplateKraLine,
    TemplateRubricLine,
)
from app.services.template import rubric, template_rubric, weights

# Template_Library columns (v18 adds Cơ sở áp dụng after Designation áp dụng)
CODE, NAME, DES, CAMPUS, KRAS, KPIS, VERSION, STATUS, BY, DATE = range(10)

EXPECTED_L2 = {'kra': 9, 'kpi': 24, 'rating_scale': 10, 'template': 8, 'template_kra_line': 34, 'template_kpi_line': 70,
               'rubric_line': 700, 'template_rubric_line': 80}                  # v20 (CR-023): TPL-LDR bỏ
HUNDRED = Decimal(100)


def _d(v: str) -> Decimal | None:
    return Decimal(v) if v.strip() else None


def _target(c: list[str]) -> Decimal:
    """Target is required (Data_Dictionary); xlsx 16.1 fills ACA-06 and COM-04 too (decision 0015 B1)."""
    if not c[5].strip():
        raise RuntimeError(f'KPI_Library {c[0]} has no target (Data_Dictionary: target required)')
    return Decimal(c[5])


def _library(db: Session) -> None:
    for c in rows('KRA', r'KRA-\d\d'):                    # KRA code, KRA, Thường dùng cho, Mô tả (bản 24, decision 0031 E3)
        db.add(Kra(kra_code=c[0], kra_name=c[1], description=c[3] or None, status='Active', **seed_values()))
    db.flush()
    for c in rows('KPI_Library', r'[A-Z]+-\d\d'):
        db.add(Kpi(kpi_code=c[0], kra_code=c[1], kpi_name=c[2], description=c[3], unit=c[4] or None, target=_target(c),
                   progress_type=c[6], achievement_input=c[7], data_source=c[8] or None, direction=c[9], cumulative=c[10],
                   status=c[11], **seed_values()))
    for c in rows('Rating_Scale', r'\d[AB]'):
        db.add(RatingScale(level_code=c[0], points=int(c[1]), label=c[2], default_from=_d(c[4]), default_to=_d(c[5]),
                           default_description=c[7]))
    db.flush()


def _custom_levels() -> tuple[dict[tuple[str, str], list[list[str]]], dict[str, list[list[str]]], dict[str, list[str]]]:
    """Global rows of Rubric_Custom: ({(template, kpi): 10 rows} of 'KPI ACA-01', {template: 10 rows} of
    'Rubric chung TPL-AST: ACA-02, …', {template: KPI codes listed on that row})."""
    kpi_rows: dict[tuple[str, str], list[list[str]]] = {}
    chung: dict[str, list[list[str]]] = {}
    listed: dict[str, list[str]] = {}
    for c in rows('Rubric_Custom', r'(KPI|Rubric chung) .+'):
        if c[2] != 'Global':
            continue
        if c[0].startswith('Rubric chung'):
            chung.setdefault(c[1].strip(), []).append(c)
            listed[c[1].strip()] = [x.strip() for x in c[0].split(':', 1)[1].split(',')]
            continue
        for tpl in [x.strip() for x in c[1].split(',')]:
            kpi_rows.setdefault((tpl, c[0].split()[1]), []).append(c)
    return kpi_rows, chung, listed


def _from_rows(dft: list[dict], custom: list[list[str]], what: str) -> list[dict]:
    by = {c[4]: c for c in custom}
    levels = [{'level_code': d['level_code'], 'enabled': 'Y' if by[d['level_code']][5] == 'On' else 'N',
               'range_from': _d(by[d['level_code']][6]), 'description': by[d['level_code']][9]} for d in dft]
    for lv, c in zip(rubric.with_to(levels), custom, strict=True):
        if not rubric.same_number(lv['range_to'], _d(c[7])):
            raise RuntimeError(f'Rubric_Custom {c[0]} {c[4]}: to {c[7]} != from of the level above')
    if errors := rubric.range_errors(rubric.with_to(levels)):
        raise RuntimeError(f'Rubric of {what} breaks BR-08.1: {errors}')
    return levels


def _rubric_chung(db: Session, t: Template, custom: list[list[str]] | None) -> None:
    levels = _from_rows(rubric.scale_levels(db), custom, f'{t.template_code} (rubric chung)') if custom else rubric.scale_levels(db)
    t.rubric_status = rubric.status_of(template_rubric.write(db, t.template_code, levels))


def _rubric(db: Session, line: TemplateKpiLine, kpi: Kpi, custom: list[list[str]] | None, sheet_status: str) -> None:
    dft = rubric.default_levels(db, line.template_code, kpi.progress_type, kpi.target)
    levels = _from_rows(dft, custom, f'{line.template_code} {kpi.kpi_code}') if custom else dft
    status = rubric.status_of(rubric.write(db, line.template_code, kpi.kpi_code, levels, dft))
    if not sheet_status.startswith(status):
        raise RuntimeError(f'Template_KPI {line.template_code} {kpi.kpi_code}: rubric {sheet_status} but seed gives {status}')
    line.rubric_status = status


def _templates(db: Session) -> None:
    custom, chung, listed = _custom_levels()
    for c in rows('Template_Library', r'TPL-[A-Z]+'):
        t = Template(template_code=c[CODE], template_name=c[NAME], version=None, status='Draft', revision=1,   # v1 at publish (0019 B3)
                     rubric_status='Default', **seed_values())
        db.add(t)
        db.flush()
        _rubric_chung(db, t, chung.get(c[0]))
        for des in [x.strip() for x in c[DES].split(',') if x.strip().startswith('DES-')]:
            db.add(TemplateDesignation(template_code=c[CODE], designation_code=des))
        for org in [x.strip() for x in (c[CAMPUS] or '').split(',') if x.strip()]:          # Cơ sở áp dụng (BR-38.9)
            db.add(TemplateApplicableCampus(template_code=c[CODE], org_code=org))
    kra_weight = {}
    for order, c in enumerate(rows('Template_KRA', r'TPL-[A-Z]+'), start=1):
        kra_weight[(c[0], c[1])] = (_d(c[3]) * HUNDRED).quantize(Decimal('0.01'))
        db.add(TemplateKraLine(template_code=c[0], kra_code=c[1], kra_weight=kra_weight[(c[0], c[1])], sort_order=order))
    db.flush()
    for c in rows('Template_KPI', r'TPL-[A-Z]+'):
        kpi = db.get(Kpi, c[4])
        w = (_d(c[8]) * HUNDRED).quantize(Decimal('0.01'))
        eff = weights.effective(kra_weight[(c[0], c[1])], w)
        if eff != (_d(c[9]) * HUNDRED).quantize(Decimal('0.0001')) or kpi.target != _d(c[10]) or kpi.kra_code != c[1] \
                or (kpi.achievement_input == 'Automation') != (c[12] == 'Y'):
            raise RuntimeError(f'Template_KPI {c[0]} {c[4]} differs from KPI_Library / Template_KRA')
        line = TemplateKpiLine(template_code=c[0], kpi_code=c[4], kra_code=c[1], weight_in_kra=w, effective_weight=eff,
                               target=kpi.target, auto_rating=c[12], rubric_status='Default')
        db.add(line)
        db.flush()
        _rubric(db, line, kpi, custom.get((c[0], c[4])), c[13])
    db.flush()
    for tpl, kpis in listed.items():                    # the KPIs that follow the rubric chung = the lines left Default
        left = [x.kpi_code for x in db.scalars(select(TemplateKpiLine).where(TemplateKpiLine.template_code == tpl,
                                                                             TemplateKpiLine.rubric_status == 'Default'))]
        if sorted(left) != sorted(kpis):
            raise RuntimeError(f'Rubric_Custom rubric chung {tpl}: lists {kpis}, Default lines are {left}')


def _check_counts(db: Session) -> None:
    for c in rows('Template_Library', r'TPL-[A-Z]+'):
        kras = db.scalar(select(func.count()).select_from(TemplateKraLine).where(TemplateKraLine.template_code == c[0]))
        kpis = db.scalar(select(func.count()).select_from(TemplateKpiLine).where(TemplateKpiLine.template_code == c[0]))
        if (kras, kpis) != (int(c[KRAS]), int(c[KPIS])):
            raise RuntimeError(f'Template_Library {c[0]}: {c[KRAS]} KRA / {c[KPIS]} KPI, seed gives {kras} / {kpis}')


def seed_l2(db: Session) -> dict[str, int]:
    _library(db)
    _templates(db)
    _check_counts(db)
    tables = (('kra', Kra), ('kpi', Kpi), ('rating_scale', RatingScale), ('template', Template),
              ('template_kra_line', TemplateKraLine), ('template_kpi_line', TemplateKpiLine), ('rubric_line', RubricLine),
              ('template_rubric_line', TemplateRubricLine))
    return {t: db.scalar(select(func.count()).select_from(m)) for t, m in tables}
