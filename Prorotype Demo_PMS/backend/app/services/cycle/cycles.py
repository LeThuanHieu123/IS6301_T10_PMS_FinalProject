"""Menu 8.2 Appraisal Cycle (PM-09): Campus HR creates / clones / edits / activates the cycles of his campus, Corporate HR
those of every campus (DR-45). A cycle shows its fixed policy read only (BR-35.5) and the lock date (BR-39.3).

The code is made here (DR-44): CYC-<năm>, CYC-<năm>-02 ... per campus; the year (of the start date) is set at creation.
Editing (DR-42): Draft = name and dates within the year; from Active only the name, plus the Mid-Year start until goal
assignment starts (BR-35.6); Closed = nothing.
"""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, audit, clock, codes, rich_text, stamps, state_machine
from app.core.actions import Action
from app.core.context import Actor
from app.core.dates import goal_lock_date
from app.core.errors import Forbidden, NotFound, RuleError
from app.core.permissions import Granted
from app.core.scope import org_subtree
from app.data.config_tables import AppraisalCycle, AppraisalPolicy
from app.data.org_tables import OrgUnit
from app.services.cycle import milestones as ms
from app.services.cycle.close import CLOSE
from app.services.cycle.stage import goal_assignment_started, running_cycle

ENTITY = 'Appraisal Cycle'


def _name_error(name: str | None) -> dict[str, str]:
    """Data_Dictionary: cycle_name Text(60), required (G4.2 F4)."""
    name = (name or '').strip()
    if not name:
        return {'cycle_name': 'Tên chu kỳ bắt buộc'}
    return {'cycle_name': 'Tên chu kỳ tối đa 60 ký tự'} if len(name) > 60 else {}


def _description_error(d: dict) -> dict[str, str]:
    """Mô tả có định dạng, không bắt buộc, tối đa 1.000 chữ (CR-015 mục 4). Sửa được cả sau khi kích hoạt, trừ Closed
    (cả chu kỳ Closed không sửa được): field prototype ngoài DR-42, BA lead chốt ở decision 0017 B2."""
    msg = rich_text.error(d.get('description'), 1000, 'Mô tả')
    return {'description': msg} if msg else {}


def _future_start(db: Session, c: AppraisalCycle, new_start: dt.date) -> dict[str, str]:
    """Moving the Mid-Year start of an Active cycle (BR-35.6): the new start and the new lock date must lie after the
    system date, since the clock only moves forward and the stage job would act late (G4.2 F2)."""
    today = clock.today(db)
    p = db.get(AppraisalPolicy, c.policy_code)
    lock = goal_lock_date(new_start, p.goal_lock_days) if p else None
    if new_start <= today or (lock and lock <= today):
        return {'my_start_date': f'Ngày mở Mid-Year mới và ngày khóa điều chỉnh mới phải sau hôm nay ({today:%d/%m/%Y})'}
    return {}


def editable_fields(db: Session, c: AppraisalCycle) -> list[str]:
    if c.status == 'Draft':
        return ['cycle_name', *ms.DATE_FIELDS]          # the code is made by the system (DR-44); the year stays (update)
    if c.status == 'Closed':
        return []
    return ['cycle_name'] + (['my_start_date'] if c.status == 'Active' and not goal_assignment_started(db, c) else [])


def _edit_guard(db, actor, g, c):
    return None if editable_fields(db, c) else ('TR', 'Chu kỳ đã Closed')


def _activate_guard(db, actor, g, c):
    if c.status != 'Draft':
        return 'TR', 'Chỉ chu kỳ Draft mới kích hoạt được'
    other = running_cycle(db, c)                                                  # DR-41 (G4.2 Q1)
    return ('DR-41', f'{c.org_code} đã có {other.cycle_code} năm {c.appraisal_year} đang chạy ({other.status}): mỗi campus '
                     'mỗi năm chỉ chạy một chu kỳ, chu kỳ này giữ ở Draft') if other else None


CREATE = Action('create', 'PM-09', 'C')
EDIT = Action('edit', 'PM-09', 'U', _edit_guard)
CLONE = Action('clone', 'PM-09', 'C')
ACTIVATE = Action('activate', 'PM-09', 'U', _activate_guard)
ALL = [EDIT, CLONE, ACTIVATE, CLOSE]             # CLOSE: menu 8.2 Đóng chu kỳ (PM-41, INC-8)


def acting_role(found: list[Granted]) -> str:
    """The role used for audit and transitions: Corporate HR when the actor has PM-09 as Corporate HR (DR-45)."""
    return 'CHR' if any(g.role == 'CHR' for g in found) else 'CAHR'


def new_code(db: Session, org: str, year: int) -> str:
    """DR-44: CYC-<năm>; the campus already has it -> CYC-<năm>-02 ... Example: C01 has CYC-2026 -> CYC-2026-02."""
    taken = db.scalars(select(AppraisalCycle.cycle_code).where(AppraisalCycle.org_code == org))
    return codes.yearly(f'CYC-{year}', taken)


def key(c: AppraisalCycle) -> str:
    return f'{c.cycle_code} {c.org_code}'


def relations(db: Session, actor: Actor, org_code: str) -> set[str]:
    return {'campus'} if org_code in org_subtree(db, actor.org_code) else set()


def get(db: Session, actor: Actor, found: list[Granted], cycle_id: int) -> AppraisalCycle:
    c = db.get(AppraisalCycle, cycle_id)
    if c is None:
        raise NotFound('Không có chu kỳ này')
    if not any(g.grant.scope == 'all' or g.grant.scope in relations(db, actor, c.org_code) for g in found):
        raise Forbidden('PM-09', 'Chu kỳ này thuộc campus khác (PM-09)')
    return c


def row(db: Session, actor: Actor, c: AppraisalCycle) -> dict:
    rel = relations(db, actor, c.org_code)
    return {'id': c.id, 'cycle_code': c.cycle_code, 'cycle_name': c.cycle_name, 'description': c.description, 'org_code': c.org_code,
            'org_name': db.get(OrgUnit, c.org_code).org_name, 'appraisal_year': c.appraisal_year,
            'start_date': c.start_date.isoformat(), 'end_date': c.end_date.isoformat(), 'policy_code': c.policy_code,
            'my_start_date': c.my_start_date.isoformat(),
            'goal_lock_date': c.goal_lock_date.isoformat() if c.goal_lock_date else None, 'status': c.status,
            'cloned_from': c.cloned_from, 'allowed_actions': actions.allowed_actions(db, actor, ALL, c, rel),
            'blocked': actions.blocked_reasons(db, actor, ALL, c, rel), **stamps.out(db, c)}


def list_cycles(db: Session, actor: Actor, found: list[Granted]) -> dict:
    scopes = {g.grant.scope for g in found}
    q = select(AppraisalCycle).order_by(AppraisalCycle.appraisal_year.desc(), AppraisalCycle.org_code)
    if 'all' not in scopes:
        q = q.where(AppraisalCycle.org_code.in_(org_subtree(db, actor.org_code)))
    own = AppraisalCycle(org_code=actor.org_code)
    can_create = bool(actions.allowed_actions(db, actor, [CREATE], own, relations(db, actor, actor.org_code)))
    return {'rows': [row(db, actor, c) for c in db.scalars(q)], 'can_create': can_create}


def _policy_params(db: Session, c: AppraisalCycle) -> dict | None:
    p = db.get(AppraisalPolicy, c.policy_code) if c.policy_code else None
    if p is None:
        return None
    return {'policy_code': p.policy_code, 'policy_name': p.policy_name, 'fixed_at': c.policy_fixed_at.isoformat(),
            'self_weight': int(p.self_weight), 'l1_weight': int(p.l1_weight), 'self_ext_max_days': p.self_ext_max_days,
            'l1_late_last_date': p.l1_late_last_date.isoformat(), 'goal_lock_days': p.goal_lock_days,
            'goal_resubmit_days': p.goal_resubmit_days}


def detail(db: Session, actor: Actor, found: list[Granted], cycle_id: int) -> dict:
    c = get(db, actor, found, cycle_id)
    r = row(db, actor, c)
    last = c.goal_lock_date - dt.timedelta(days=1) if c.goal_lock_date else None      # last day of the window (BR-39.3)
    warning = ms.adjustment_warning(c)
    return {**r, **{f: getattr(c, f).isoformat() for f in ms.DATE_FIELDS},
            'last_adjust_date': last.isoformat() if last else None, 'policy': _policy_params(db, c),
            'warnings': [warning] if warning else [],
            'editable_fields': editable_fields(db, c) if 'edit' in r['allowed_actions'] else []}


def clone_preview(db: Session, actor: Actor, found: list[Granted], cycle_id: int, year: int) -> dict:
    """Values for the clone form: dates of the source moved to `year`, no policy (BR-35.5)."""
    src = get(db, actor, found, cycle_id)
    actions.ensure(db, actor, CLONE, src, relations(db, actor, src.org_code))
    n = year - src.appraisal_year
    swap = lambda s: s.replace(str(src.appraisal_year), str(year))         # noqa: E731  CYC-2025 -> CYC-2026
    return {'clone_from_id': src.id, 'org_code': src.org_code, 'cycle_name': swap(src.cycle_name),
            **{f: ms.shift_year(getattr(src, f), n) for f in ms.DATE_FIELDS}}


def create(db: Session, actor: Actor, found: list[Granted], d: dict) -> dict:
    """Campus HR: own campus (PM-09 C/campus). Corporate HR: any campus (DR-45), chosen in the form for a new cycle, the
    campus of the source for a clone. clone_from_id = a cycle of that campus; policy never copied (BR-35.5)."""
    src = get(db, actor, found, d['clone_from_id']) if d.get('clone_from_id') else None
    org = src.org_code if src else (d.get('org_code') or actor.org_code)
    unit = db.get(OrgUnit, org)
    if unit is None or unit.org_type != 'Campus':
        raise RuleError('PM-09', 'Chưa lưu được chu kỳ: chọn campus', {'org_code': 'Chọn campus của chu kỳ (C01 - C05)'})
    actions.ensure(db, actor, CREATE, AppraisalCycle(org_code=org), relations(db, actor, org))
    errors = ms.order_errors(d)
    errors.update(_name_error(d.get('cycle_name')))
    errors.update(_description_error(d))
    if errors:
        raise RuleError('PM-09', 'Chưa lưu được chu kỳ: ' + '; '.join(errors.values()), errors)
    year = d['start_date'].year
    c = AppraisalCycle(cycle_code=new_code(db, org, year), cycle_name=d['cycle_name'].strip(), description=rich_text.clean(d.get('description')),
                       org_code=org, appraisal_year=year,
                       cloned_from=src.cycle_code if src else None, cloned_from_id=src.id if src else None,
                       status=None, **{f: d[f] for f in ms.DATE_FIELDS})
    reason = f'Clone từ {key(src)}' if src else 'Tạo mới'
    state_machine.transition(db, ENTITY, c, key(c), 'create_or_clone_cycle', actor, acting_role(found), reason=reason)
    db.add(c)
    db.flush()
    return detail(db, actor, found, c.id)


def update(db: Session, actor: Actor, found: list[Granted], cycle_id: int, d: dict) -> dict:
    c = get(db, actor, found, cycle_id)
    actions.ensure(db, actor, EDIT, c, relations(db, actor, c.org_code))
    allowed = set(editable_fields(db, c))
    merged = {f: (d.get(f) if f in allowed else getattr(c, f)) for f in ['cycle_name', *ms.DATE_FIELDS]}
    started = c.status == 'Active' and goal_assignment_started(db, c)
    locked = {f: (f'Khóa: {c.cycle_code} ({c.org_code}) đã bắt đầu giao mục tiêu (BR-35.10)' if started and f == 'my_start_date'
                  else 'Khóa từ khi chu kỳ kích hoạt')
              for f in merged if f not in allowed and d.get(f) not in (None, getattr(c, f))}
    errors = {**locked, **ms.order_errors(merged), **_name_error(merged['cycle_name']), **_description_error(d)}
    if 'start_date' not in errors and merged['start_date'] and merged['start_date'].year != c.appraisal_year:
        errors['start_date'] = f'Năm của chu kỳ đặt lúc tạo ({c.cycle_code}: {c.appraisal_year}); muốn năm khác thì clone (DR-44)'
    if c.status == 'Active' and 'my_start_date' not in errors and merged['my_start_date'] != c.my_start_date:
        errors.update(_future_start(db, c, merged['my_start_date']))
    if errors:
        code = ('BR-35.10' if 'my_start_date' in locked and started else 'BR-35.6') if locked else 'PM-09'
        raise RuleError(code, 'Chưa lưu được chu kỳ: ' + '; '.join(errors.values()), errors)
    changed = [ms.LABEL.get(f, f) for f in allowed if merged[f] != getattr(c, f)]
    description = rich_text.clean(d.get('description'))
    if 'description' in d and description != c.description:
        changed.append('Mô tả')
        c.description = description
    for f in allowed:
        setattr(c, f, merged[f].strip() if isinstance(merged[f], str) else merged[f])
    if c.policy_code:
        ms.refresh_lock_date(c, db.get(AppraisalPolicy, c.policy_code))     # BR-35.6, BR-39.3
    if changed:
        audit.log(db, entity=ENTITY, key=key(c), event='edit_cycle', actor=actor, actor_role=acting_role(found), reason='Sửa: ' + ', '.join(changed))
    db.flush()
    return detail(db, actor, found, c.id)
