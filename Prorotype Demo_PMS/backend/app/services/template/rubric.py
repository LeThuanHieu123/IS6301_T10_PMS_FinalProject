"""Rubric of a KPI line: 10 levels 1A … 5B (docx 6.2, 6.3; BR-04, BR-05, BR-07 - BR-09).

- Default rubric of a KPI line (BR-04.1, BR-05.1, CR-011): the rubric chung of its template (template_rubric.py; made
  from sheet Rating_Scale with the template); KPI Number: % × target of the KPI (COM-01 target 4.2 → 1A from 5.46).
  Description and Enable Rating come from the rubric chung too.
- Range rule (BR-08.1): from is included, to is not; only `from` is typed, `to` = from of the level above, so ranges are
  continuous; from = to means exactly that value and wins (3A = 100%). 5B has no lower bound.
- Enable Rating off (BR-09.1): the range of the level goes to the next enabled level below (TPL-AST 1A off: 1B from 110%).
- Flags is_default_range / is_default_desc compare with the default values; Enable Rating belongs to the range part.
- A KPI changed in 2.1 (target, progress type): only a rubric whose 10 ranges are all still default follows it.
- Rubric chung changed (template_rubric.follow): every KPI line still Default takes it; a Customized line keeps its own.
"""
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import state_machine
from app.core.context import SYSTEM
from app.data.library_tables import Kpi, RatingScale
from app.data.template_tables import RubricLine, Template, TemplateKpiLine, TemplateRubricLine

LEVELS = ('1A', '1B', '2A', '2B', '3A', '3B', '4A', '4B', '5A', '5B')     # best → lowest
GLOBAL = 'Global'
Q = Decimal('0.0001')
ENTITY = 'Rubric'


def scale(db: Session) -> list[RatingScale]:
    return sorted(db.scalars(select(RatingScale)), key=lambda s: LEVELS.index(s.level_code))


def times(pct: Decimal | None, progress_type: str, target: Decimal | None) -> Decimal | None:
    """A level of a rubric chung (in %) for one KPI: KPI Number = % × target (BR-05.1), Percentage stays in %."""
    if pct is None:
        return None
    return (pct * target / 100).quantize(Q) if progress_type == 'Number' else pct


def scale_levels(db: Session) -> list[dict]:
    """The 10 levels of sheet Rating_Scale (% of target): first content of a rubric chung, and what it resets to."""
    return [{'level_code': s.level_code, 'enabled': 'Y', 'range_from': s.default_from, 'range_to': s.default_to,
             'description': s.default_description} for s in scale(db)]


def template_levels(db: Session, template_code: str) -> list[dict]:
    """Rubric chung of a template (CR-011), in %."""
    q = select(TemplateRubricLine).where(TemplateRubricLine.template_code == template_code)
    rows = sorted(db.scalars(q), key=lambda x: LEVELS.index(x.level_code))
    if len(rows) != len(LEVELS):
        raise RuntimeError(f'{template_code}: rubric chung must have 10 levels, has {len(rows)}')
    return as_levels(rows)


def default_levels(db: Session, template_code: str, progress_type: str, target: Decimal | None) -> list[dict]:
    """Default rubric of a KPI line = rubric chung of its template; KPI Number: % × target (BR-05.1)."""
    return [{**lv, 'range_from': times(lv['range_from'], progress_type, target), 'range_to': times(lv['range_to'], progress_type, target)}
            for lv in template_levels(db, template_code)]


def with_to(levels: list[dict]) -> list[dict]:
    """to of each level = from of the level above (BR-08.1); 1A has no upper bound, 5B no lower bound."""
    out = []
    for i, lv in enumerate(levels):
        out.append({**lv, 'range_from': None if i == len(LEVELS) - 1 else lv['range_from'],
                    'range_to': None if i == 0 else levels[i - 1]['range_from']})
    return out


def same_number(a: Decimal | None, b: Decimal | None) -> bool:
    return (a is None and b is None) or (a is not None and b is not None and Decimal(a) == Decimal(b))


def flags(lv: dict, default: dict) -> tuple[str, str]:
    rng = (lv['enabled'] == default['enabled'] and same_number(lv['range_from'], default['range_from'])
           and same_number(lv['range_to'], default['range_to']))
    return ('Y' if rng else 'N'), ('Y' if lv['description'] == default['description'] else 'N')


def status_of(lines) -> str:
    return 'Default' if all(x.is_default_range == 'Y' and x.is_default_desc == 'Y' for x in lines) else 'Customized'


def status_of_levels(levels: list[dict]) -> str:
    """The same rule as status_of for a rubric kept as dicts with the two flags (goal line, bản đang dùng): Default only
    while every level still has both flags Y (Mid-Year drawer, CR-026)."""
    return 'Default' if all(lv.get('is_default_range') == 'Y' and lv.get('is_default_desc') == 'Y' for lv in levels) else 'Customized'


def _bad_number(v: Decimal) -> bool:
    return not v.is_finite() or v.as_tuple().exponent < -4 or abs(v) >= Decimal('1e10')


def range_errors(levels: list[dict]) -> dict[str, str]:
    """BR-08.1 (froms going down, one 'exact' level at most between two neighbours), BR-09.1 (5B stays on). Keys
    level.<code>.<field> so the dialog shows each reason under its input."""
    if [lv['level_code'] for lv in levels] != list(LEVELS):
        return {'levels': 'Rubric phải có đủ 10 mức 1A … 5B'}
    e = {}
    froms = [lv['range_from'] for lv in levels]
    for i, lv in enumerate(levels):
        key = f'level.{lv["level_code"]}'
        desc = (lv['description'] or '').strip()
        if not desc:
            e[f'{key}.description'] = 'Description bắt buộc'
        elif len(desc) > 500:
            e[f'{key}.description'] = 'Description tối đa 500 ký tự'
        if i < len(LEVELS) - 1 and froms[i] is None:
            e[f'{key}.range_from'] = 'Nhập from (tính cả from)'
        elif froms[i] is not None and _bad_number(froms[i]):
            e[f'{key}.range_from'] = 'From là số, tối đa 4 chữ số thập phân'
    if levels[-1]['enabled'] != 'Y':
        e['level.5B.enabled'] = '5B không tắt được: không có mức kế dưới để gộp range, range sẽ bị hở (BR-08.1, BR-09.1)'
    if any(k.endswith('range_from') for k in e):
        return e
    for i in range(1, len(LEVELS) - 1):
        key = f'level.{LEVELS[i]}.range_from'
        if froms[i] > froms[i - 1]:
            e[key] = f'From phải nhỏ hơn hoặc bằng from của {LEVELS[i - 1]} để range liên tục, không chồng lấn (BR-08.1)'
        elif i >= 2 and froms[i] == froms[i - 1] == froms[i - 2]:
            e[key] = f'{LEVELS[i - 1]} đã là mức "đúng giá trị" (from = to): mức kế dưới phải có from nhỏ hơn (BR-08.1)'
    for i, lv in enumerate(levels):                     # stored rubric (Publish check): to = from of the level above
        above = None if i == 0 else froms[i - 1]
        if not same_number(lv.get('range_to'), above):
            e[f'level.{lv["level_code"]}.range_to'] = (f'To của {lv["level_code"]} phải bằng from của {LEVELS[i - 1]} để range '
                                                      'liên tục (BR-08.1)' if i else '1A không có to (BR-08.1)')
    return e


def effective(levels: list[dict]) -> list[dict]:
    """Range each level really covers after Enable Rating off (BR-09.1). A level that is off shows where its range went;
    an enabled level takes the ranges of the levels that are off right above it."""
    out = []
    for i, lv in enumerate(levels):
        below_exact = i + 1 < len(levels) and levels[i + 1]['range_from'] is not None and \
            same_number(levels[i + 1]['range_from'], levels[i + 1]['range_to']) and same_number(levels[i + 1]['range_from'], lv['range_from'])
        if lv['enabled'] != 'Y':
            to = next(LEVELS[k] for k in range(i + 1, len(levels)) if levels[k]['enabled'] == 'Y')
            out.append({'merged_into': to, 'absorbs': [], 'eff_from': None, 'eff_to': None,
                        'eff_from_exclusive': False, 'eff_to_inclusive': False})
            continue
        top = i
        while top > 0 and levels[top - 1]['enabled'] != 'Y':
            top -= 1
        top_lv = levels[top]
        out.append({'merged_into': None, 'absorbs': list(LEVELS[top:i]), 'eff_from': lv['range_from'],
                    'eff_to': top_lv['range_to'] if top < i else lv['range_to'], 'eff_from_exclusive': below_exact,
                    'eff_to_inclusive': top < i and top_lv['range_from'] is not None and same_number(top_lv['range_from'], top_lv['range_to'])})
    return out


def lines_of(db: Session, template_code: str, kpi_code: str, scope: str = GLOBAL) -> list[RubricLine]:
    q = select(RubricLine).where(RubricLine.template_code == template_code, RubricLine.kpi_code == kpi_code,
                                 RubricLine.scope == scope)
    return sorted(db.scalars(q), key=lambda x: LEVELS.index(x.level_code))


def as_levels(lines: list[RubricLine]) -> list[dict]:
    return [{'level_code': x.level_code, 'enabled': x.enabled, 'range_from': x.range_from, 'range_to': x.range_to,
             'description': x.description} for x in lines]


def write(db: Session, template_code: str, kpi_code: str, levels: list[dict], defaults: list[dict]) -> list[RubricLine]:
    """Store the 10 levels (new rows or the existing ones) with their default flags."""
    have = {x.level_code: x for x in lines_of(db, template_code, kpi_code)}
    out = []
    for lv, dft in zip(with_to(levels), defaults, strict=True):
        x = have.get(lv['level_code']) or RubricLine(template_code=template_code, kpi_code=kpi_code, scope=GLOBAL,
                                                     level_code=lv['level_code'])
        x.enabled, x.range_from, x.range_to, x.description = lv['enabled'], lv['range_from'], lv['range_to'], lv['description'].strip()
        x.is_default_range, x.is_default_desc = flags({**lv, 'description': x.description}, dft)
        db.add(x)
        out.append(x)
    db.flush()
    return out


def generate_default(db: Session, line: TemplateKpiLine, kpi: Kpi) -> None:
    """BR-04.1, PM-07: the system makes the default rubric of a new KPI line (Rubric - → Default, actor System)."""
    state_machine.transition(db, ENTITY, line, f'{line.template_code}/{kpi.kpi_code}', 'create_template_line', SYSTEM, 'SYS')
    dft = default_levels(db, line.template_code, kpi.progress_type, kpi.target)
    write(db, line.template_code, kpi.kpi_code, dft, dft)


def refresh_defaults_for_kpi(db: Session, kpi: Kpi) -> list[str]:
    """Target or progress type of a KPI changed in 2.1, in templates that can still be edited (Draft / Revoked; a KPI in
    a Published template has these fields locked, BR-42.2). Returns the codes of the templates touched.
    - Rubric whose 10 levels still have the default range: the range follows the new default (BR-05.1: rubric chung
      × new target), descriptions kept. Example: TPL-01 OPS-03 target 4.2 → 4: 1A from 5.46 → 5.2, 3A exactly 4.2 → exactly 4.
    - Rubric whose range Corporate HR changed (one level or more): kept as it is, so the 10 levels stay continuous
      (BR-08.1). Example: TPL-NAS OPS-03 keeps 1A from 4.8 and 3A exactly 4.2. Only the 'still default' flags are
      compared again with the new default. Status Default / Customized stays: only Corporate HR's edits change it."""
    q = (select(TemplateKpiLine).join(Template, Template.template_code == TemplateKpiLine.template_code)
         .where(TemplateKpiLine.kpi_code == kpi.kpi_code, Template.status != 'Published'))
    touched = []
    for line in db.scalars(q).all():
        dft = default_levels(db, line.template_code, kpi.progress_type, kpi.target)
        lines = lines_of(db, line.template_code, kpi.kpi_code)
        levels = as_levels(lines)
        if all(x.is_default_range == 'Y' for x in lines):
            levels = [{**lv, 'enabled': d['enabled'], 'range_from': d['range_from']} for lv, d in zip(levels, dft, strict=True)]
        write(db, line.template_code, kpi.kpi_code, levels, dft)
        touched.append(line.template_code)
    return touched
