"""Save the information and the KRA - KPI lines of a template bản gốc (create, or edit while Draft / Revoked).

Form d = {template_name, designation_codes, applicable_campus_codes, kras: [{kra_code, kra_weight, kpis: [{kpi_code, weight_in_kra} |
{new_kpi: {...KPI form}, weight_in_kra}]}]}. Checks (each reason under its input):
  - weights required, every KRA and KPI more than 0 up to 100% (BR-02.1, DR-10 of docs v26: 0% refused even on a Draft
    save); totals may be short on save (BR-02.2, DR-03);
  - a KPI added to the template must be Active (BR-01.1) and belong to that KRA (Data_Dictionary Template KPI line);
  - a KPI created inside the template goes into the library as Draft, without weight (BR-03.3).
Effective weight is worked out on save (BR-03.2); a new KPI line gets its default rubric (BR-04.1)."""
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core import rich_text
from app.core.context import Actor
from app.core.errors import Forbidden, RuleError
from app.core.permissions import grants
from app.data.library_tables import Kpi, Kra
from app.data.org_tables import Designation
from app.data.template_tables import RubricLine, Template, TemplateApplicableCampus, TemplateDesignation, TemplateKpiLine, TemplateKraLine
from app.services.library import kpi_rules, kpis
from app.services.org.campuses import active_campuses
from app.services.template import weights
from app.services.template.content import kpi_lines, kra_lines
from app.services.template.rubric import generate_default


def _kpi_errors(db: Session, kra_code: str, rows: list[dict], have: set[str], seen: set[str]) -> dict[str, str]:
    e = {}
    for i, r in enumerate(rows):
        w = weights.weight_error(r.get('weight_in_kra'), 'KPI')                  # DR-10: never 0%
        if r.get('new_kpi') is not None:
            key = f'new.{kra_code}.{i}'
            if w:
                e[f'{key}.weight_in_kra'] = w
            v = kpi_rules.clean({**r['new_kpi'], 'kra_code': kra_code})
            e.update({f'{key}.{f}': m for f, m in kpi_rules.field_errors(db, v, None).items()})
            continue
        code = r.get('kpi_code')
        k = db.get(Kpi, code) if code else None
        key = f'kpi.{code}'
        if w:
            e[f'{key}.weight_in_kra'] = w
        if k is None:
            e[f'{key}.kpi_code'] = 'Không có KPI này trong library'
        elif k.kra_code != kra_code:
            e[f'{key}.kpi_code'] = f'{code} thuộc {k.kra_code}, không đặt dưới {kra_code} được'
        elif code in seen:
            e[f'{key}.kpi_code'] = f'{code} đã có trong template'
        elif code not in have and k.status != 'Active':
            e[f'{key}.kpi_code'] = f'{code} đang {k.status}: chỉ KPI Active được thêm vào template (BR-01.1)'
        seen.add(code)
    return e


def errors(db: Session, d: dict, have: set[str], have_kras: set[str] = frozenset()) -> dict[str, str]:
    """have / have_kras = KPI / KRA codes already in the template (they may stay even if no longer Active; Publish
    checks them). The template's description is optional, at most 1,500 letters with its format (CR-014 mục 3, CR-015 mục 4)."""
    e = {}
    if (msg := rich_text.error(d.get('description'), 1500, 'Mô tả')):
        e['description'] = msg
    name = (d.get('template_name') or '').strip()
    if not name or len(name) > 60:
        e['template_name'] = 'Tên template bắt buộc' if not name else 'Tên template tối đa 60 ký tự'
    known = set(db.scalars(select(Designation.designation_code)))
    if not set(d.get('designation_codes') or []) <= known:
        e['designation_codes'] = 'Chỉ chọn chức danh có trong HRMS'
    if not set(d.get('applicable_campus_codes') or []) <= set(active_campuses(db)):
        e['applicable_campus_codes'] = 'Chỉ chọn campus đang hoạt động'                    # BR-38.9 (v18)
    seen_kra, seen_kpi = set(), set()
    for k in d.get('kras') or []:
        code = k.get('kra_code')
        if db.get(Kra, code or '') is None or code in seen_kra:
            e['kras'] = f'KRA {code} không có trong library hoặc bị thêm hai lần'
            continue
        if code not in have_kras and db.get(Kra, code).status != 'Active':
            e[f'kra.{code}.kra_code'] = f'{code} đang Inactive: chỉ KRA Active được thêm vào template (CR-014)'
        seen_kra.add(code)
        if w := weights.weight_error(k.get('kra_weight'), 'KRA'):              # DR-10: never 0%
            e[f'kra.{code}.kra_weight'] = w
        e.update(_kpi_errors(db, code, k.get('kpis') or [], have, seen_kpi))
    return e


def refuse(e: dict[str, str]) -> None:
    if not e:
        return
    code = ('BR-01.1' if any('BR-01.1' in m for m in e.values()) else 'BR-42.3' if any(k.endswith('.cumulative') for k in e)
            else 'BR-02.1' if any(k.endswith(('weight', 'weight_in_kra')) for k in e) else 'PM-05')
    raise RuleError(code, 'Chưa lưu được template: ' + '; '.join(e.values()), e)


def _new_line(db: Session, t: Template, kpi: Kpi, kra: dict, w) -> TemplateKpiLine:
    line = TemplateKpiLine(template_code=t.template_code, kpi_code=kpi.kpi_code, kra_code=kra['kra_code'],
                           weight_in_kra=weights.dec(w), effective_weight=weights.effective(kra['kra_weight'], w),
                           target=kpi.target, auto_rating='Y' if kpi.achievement_input == 'Automation' else 'N')
    generate_default(db, line, kpi)            # rubric status - → Default first (NOT NULL), then the 10 lines
    db.add(line)
    db.flush()
    return line


def apply(db: Session, actor: Actor, t: Template, d: dict) -> None:
    """Replace the information and lines of t with the form (already checked)."""
    if any(p.get('new_kpi') is not None for k in d.get('kras') or [] for p in k.get('kpis') or []) and not grants(actor, 'PM-04', 'C'):
        raise Forbidden('PM-04', 'Tạo KPI mới cần quyền tạo KPI trong library')
    t.template_name = d['template_name'].strip()
    t.description = rich_text.clean(d.get('description'))
    db.execute(delete(TemplateDesignation).where(TemplateDesignation.template_code == t.template_code))
    for code in sorted(set(d.get('designation_codes') or [])):
        db.add(TemplateDesignation(template_code=t.template_code, designation_code=code))
    db.execute(delete(TemplateApplicableCampus).where(TemplateApplicableCampus.template_code == t.template_code))
    for org in sorted(set(d.get('applicable_campus_codes') or [])):                        # Cơ sở áp dụng (BR-38.9)
        db.add(TemplateApplicableCampus(template_code=t.template_code, org_code=org))
    wanted = {k['kra_code']: k for k in d.get('kras') or []}
    keep_kpis = {p['kpi_code'] for k in wanted.values() for p in k.get('kpis') or [] if p.get('new_kpi') is None}
    old_lines = {p.kpi_code: p for p in kpi_lines(db, t.template_code)}
    for code, line in old_lines.items():
        if code not in keep_kpis or line.kra_code not in wanted:
            db.execute(delete(RubricLine).where(RubricLine.template_code == t.template_code, RubricLine.kpi_code == code))
            db.delete(line)
    db.flush()
    for kl in kra_lines(db, t.template_code):
        if kl.kra_code not in wanted:
            db.delete(kl)
    db.flush()
    have_kra = {kl.kra_code: kl for kl in kra_lines(db, t.template_code)}
    for order, (code, k) in enumerate(wanted.items(), start=1):
        kl = have_kra.get(code) or TemplateKraLine(template_code=t.template_code, kra_code=code)
        kl.kra_weight, kl.sort_order = weights.dec(k['kra_weight']), order
        db.add(kl)
    db.flush()
    for k in wanted.values():
        for p in k.get('kpis') or []:
            if p.get('new_kpi') is not None:
                kpi = kpis.make(db, actor, {**p['new_kpi'], 'kra_code': k['kra_code']})
                _new_line(db, t, kpi, k, p['weight_in_kra'])
            elif (line := old_lines.get(p['kpi_code'])) is not None and line.kra_code == k['kra_code']:
                line.weight_in_kra = weights.dec(p['weight_in_kra'])
                line.effective_weight = weights.effective(k['kra_weight'], p['weight_in_kra'])
            else:
                _new_line(db, t, db.get(Kpi, p['kpi_code']), k, p['weight_in_kra'])
    db.flush()
