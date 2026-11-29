"""Corporate HR edits the rubrics of a template bản gốc while it is Draft or Revoked (BR-06.1, BR-07.1, PM-08): the
rubric of one KPI line, or the rubric chung of the template (CR-011: KPI lines still Default follow it, see
template_rubric.py), and Reset To Default of either (range only, description only, or both; a KPI line goes back to
the rubric chung, the rubric chung to Rating_Scale). Status Default / Customized follows the content:
  edit that leaves a change      Default → Customized (save_rubric_edit)
  reset of a part                Customized → Customized (reset_partial)
  reset (or edit) back to the default in full   Customized → Default (reset_both)
Levels in: [{level_code, enabled: bool, range_from, description}] for 1A … 5B; `to` is never typed (BR-08.1)."""
from decimal import Decimal, InvalidOperation

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, state_machine
from app.core.context import Actor
from app.core.errors import NotFound, RuleError
from app.core.permissions import Granted
from app.data.library_tables import Kpi
from app.data.template_tables import Template, TemplateKpiLine
from app.services.template import revision, rubric, template_actions, template_rubric
from app.services.template.templates import detail, get

PARTS = ('range', 'description', 'both')


def _num(v):
    if v is None or v == '':
        return None
    try:
        return Decimal(str(v))
    except InvalidOperation:
        return Decimal('NaN')


def parse(levels: list[dict]) -> list[dict]:
    out = [{'level_code': lv.get('level_code'), 'enabled': 'Y' if lv.get('enabled', True) else 'N',
            'range_from': _num(lv.get('range_from')), 'description': (lv.get('description') or '').strip()} for lv in levels]
    return rubric.with_to(out) if [x['level_code'] for x in out] == list(rubric.LEVELS) else out


def _refuse(e: dict[str, str]) -> None:
    if e:
        raise RuleError('BR-08.1', 'Chưa lưu được rubric: ' + '; '.join(e.values()), e)


def _start(db: Session, actor: Actor, code: str, rev: int | None) -> Template:
    t = get(db, code)
    revision.check(t, rev)                         # DR-05 first
    actions.ensure(db, actor, template_actions.EDIT_RUBRIC, t, set())
    return t


def _line(db: Session, code: str, kpi_code: str) -> tuple[TemplateKpiLine, Kpi]:
    line = db.scalar(select(TemplateKpiLine).where(TemplateKpiLine.template_code == code, TemplateKpiLine.kpi_code == kpi_code))
    if line is None:
        raise NotFound(f'{kpi_code} không có trong {code}')
    return line, db.get(Kpi, kpi_code)


def _store(db: Session, actor: Actor, line: TemplateKpiLine, kpi: Kpi, levels: list[dict], event: str | None = None) -> None:
    dft = rubric.default_levels(db, line.template_code, kpi.progress_type, kpi.target)
    new = rubric.status_of(rubric.write(db, line.template_code, kpi.kpi_code, levels, dft))
    key = f'{line.template_code}/{kpi.kpi_code}'
    if event:                                                   # reset: always a step, even partial with no change
        state_machine.transition(db, rubric.ENTITY, line, key, 'reset_both' if new == 'Default' else event, actor, 'CHR')
    elif new != line.rubric_status:
        state_machine.transition(db, rubric.ENTITY, line, key, 'save_rubric_edit' if new == 'Customized' else 'reset_both', actor, 'CHR')


def _same(a: list[dict], b: list[dict]) -> bool:
    return all(rubric.same_number(x['range_from'], y['range_from']) and x['enabled'] == y['enabled']
               and x['description'] == y['description'] for x, y in zip(a, b, strict=True))


def edit_one(db: Session, actor: Actor, found: list[Granted], code: str, kpi_code: str, rev: int | None, levels: list[dict]) -> dict:
    t = _start(db, actor, code, rev)
    line, kpi = _line(db, code, kpi_code)
    new = parse(levels)
    _refuse(rubric.range_errors(new))
    if _same(new, rubric.as_levels(rubric.lines_of(db, code, kpi_code))):
        raise RuleError('BR-06.1', 'Không có thay đổi để lưu')
    _store(db, actor, line, kpi, new)
    revision.bump(t)
    db.flush()
    return detail(db, actor, found, code)


def reset(db: Session, actor: Actor, found: list[Granted], code: str, kpi_code: str, rev: int | None, part: str) -> dict:
    """BR-07.1: Reset To Default of one KPI rubric, back to the rubric chung of the template (range part: Enable Rating
    too). Example TPL-AST ACA-01, reset range: 1A off, 1B from 110% as the rubric chung; its own descriptions kept."""
    t = _start(db, actor, code, rev)
    line, kpi = _line(db, code, kpi_code)
    _part(part)
    if line.rubric_status != 'Customized':
        raise RuleError('TR', f'Rubric {kpi_code} đang Default: không có gì để reset')
    cur = rubric.as_levels(rubric.lines_of(db, code, kpi_code))
    dft = rubric.default_levels(db, code, kpi.progress_type, kpi.target)      # = rubric chung of the template (CR-011)
    new = [{**c, **({'enabled': d['enabled'], 'range_from': d['range_from']} if part != 'description' else {}),
            **({'description': d['description']} if part != 'range' else {})} for c, d in zip(cur, dft, strict=True)]
    _store(db, actor, line, kpi, new, event='reset_partial')
    revision.bump(t)
    db.flush()
    return detail(db, actor, found, code)


def _part(part: str) -> None:
    if part not in PARTS:
        raise RuleError('BR-07.1', 'Chọn phần reset: range, description hoặc cả hai', {'part': 'Chọn phần reset'})


def edit_template(db: Session, actor: Actor, found: list[Granted], code: str, rev: int | None, levels: list[dict]) -> dict:
    """CR-011 (BR-06.1): Corporate HR saves the rubric chung (in %); KPI lines still Default follow (TS-05.1)."""
    t = _start(db, actor, code, rev)
    new = parse(levels)
    _refuse(rubric.range_errors(new))
    if _same(new, rubric.template_levels(db, code)):
        raise RuleError('BR-06.1', 'Không có thay đổi để lưu')
    template_rubric.store(db, actor, t, new)
    revision.bump(t)
    db.flush()
    return detail(db, actor, found, code)


def reset_template(db: Session, actor: Actor, found: list[Granted], code: str, rev: int | None, part: str) -> dict:
    """BR-07.1: Reset To Default of the rubric chung, back to Rating_Scale; KPI lines still Default follow."""
    t = _start(db, actor, code, rev)
    _part(part)
    if t.rubric_status != 'Customized':
        raise RuleError('TR', 'Rubric chung đang Default: không có gì để reset')
    cur = rubric.template_levels(db, code)
    new = [{**c, **({'enabled': d['enabled'], 'range_from': d['range_from']} if part != 'description' else {}),
            **({'description': d['description']} if part != 'range' else {})} for c, d in zip(cur, rubric.scale_levels(db), strict=True)]
    template_rubric.store(db, actor, t, new, event='reset_partial')
    revision.bump(t)
    db.flush()
    return detail(db, actor, found, code)
