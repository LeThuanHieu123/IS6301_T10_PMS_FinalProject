"""Menu 8.1 Appraisal Policy (PM-10, BR-35): list, detail, create / clone, save, switch on / off, delete.

Who sees what: Corporate HR every policy; Campus HR only policies that are Active for his campus or that a cycle of
his campus fixed (BR-35.1); L1 / Employee have no menu 8.1 (MN-8.1; their view of the ratio comes in INC-7).
"""
from decimal import Decimal

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core import actions, clock, codes, rich_text, stamps, state_machine
from app.core.context import Actor
from app.core.errors import Forbidden, NotFound, RuleError
from app.core.permissions import Granted, grants
from app.core.scope import org_subtree
from app.data.config_tables import AppraisalPolicy, AppraisalPolicyCampus, AppraisalPolicyVersion
from app.data.system_tables import AuditLog
from app.services.cycle.milestones import refresh_lock_dates
from app.services.cycle.stage import cycles_with_policy
from app.services.org.people import display_name
from app.services.policy import actions as acts
from app.services.policy import fields, locks, rules

ENTITY = 'Appraisal Policy'


def get(db: Session, code: str) -> AppraisalPolicy:
    p = db.get(AppraisalPolicy, code)
    if p is None:
        raise NotFound('Không có policy này')
    return p


def _hr_scopes(found: list[Granted]) -> set[str]:
    scopes = {g.grant.scope for g in found if g.role in ('CHR', 'CAHR')}
    if not scopes:
        raise Forbidden('PM-10', 'Menu 8.1 chỉ dành cho Corporate HR và Campus HR (MN-8.1)')
    return scopes


def visible_to_campus(db: Session, p: AppraisalPolicy, campus: str | None) -> bool:
    """BR-35.1: Active and applies to the campus, or fixed into a cycle of the campus."""
    if p.is_active == 'Y' and campus in fields.campuses_of(db, p.policy_code):
        return True
    return any(c.org_code == campus for c in cycles_with_policy(db, p.policy_code))


def _visible(db: Session, actor: Actor, scopes: set[str], p: AppraisalPolicy) -> bool:
    return 'all' in scopes or visible_to_campus(db, p, actor.org_code)


def row(db: Session, actor: Actor, p: AppraisalPolicy) -> dict:
    return {'policy_code': p.policy_code, 'policy_name': p.policy_name, 'appraisal_year': p.appraisal_year,
            'campuses': fields.campuses_of(db, p.policy_code), 'self_weight': int(p.self_weight), 'l1_weight': int(p.l1_weight),
            'status': p.status, 'created_by': display_name(db, p.created_by), 'updated_by': display_name(db, p.updated_by),
            'updated_at': p.updated_at.date().isoformat(), 'version': p.version,
            'allowed_actions': actions.allowed_actions(db, actor, acts.ALL, p, set()),
            'blocked': actions.blocked_reasons(db, actor, acts.ALL, p, set()), **stamps.out(db, p)}


def list_policies(db: Session, actor: Actor, found: list[Granted]) -> dict:
    scopes = _hr_scopes(found)
    ps = db.scalars(select(AppraisalPolicy).order_by(AppraisalPolicy.appraisal_year.desc(), AppraisalPolicy.policy_code))
    return {'rows': [row(db, actor, p) for p in ps if _visible(db, actor, scopes, p)],
            'can_create': bool(grants(actor, 'PM-10', 'C'))}


def detail(db: Session, actor: Actor, found: list[Granted], code: str) -> dict:
    p = get(db, code)
    scopes = _hr_scopes(found)
    if not _visible(db, actor, scopes, p):
        raise Forbidden('PM-10', 'Policy này ngoài phạm vi của bạn (BR-35.1)')
    cycles = cycles_with_policy(db, code)
    mine = org_subtree(db, actor.org_code)
    shown = cycles if 'all' in scopes else [c for c in cycles if c.org_code in mine]     # PM-09 R/campus (G4.2 F5)
    return {**row(db, actor, p), 'description': p.description, 'self_ext_max_days': p.self_ext_max_days,
            'l1_late_last_date': p.l1_late_last_date.isoformat(), 'goal_lock_days': p.goal_lock_days,
            'goal_resubmit_days': p.goal_resubmit_days, 'cloned_from': p.cloned_from, 'change_reason': p.change_reason,
            'locked_fields': locks.locked_fields(db, p, cycles),
            'fixed_campuses': sorted(locks.fixed_campuses(cycles)),
            'cycles': [{'id': c.id, 'cycle_code': c.cycle_code, 'org_code': c.org_code, 'status': c.status} for c in shown]}


def new_code(db: Session, year: int) -> str:
    """BR-35.11, DR-44: POL-<năm>, then POL-<năm>-02 ... Codes in the audit log count too, so the code of a deleted policy
    is never given again (its History stays its own). Example: POL-2026 exists, a clone for 2026 becomes POL-2026-02."""
    like = f'POL-{year}%'
    taken = set(db.scalars(select(AppraisalPolicy.policy_code).where(AppraisalPolicy.policy_code.like(like))))
    taken |= set(db.scalars(select(AuditLog.entity_key).where(AuditLog.entity == ENTITY, AuditLog.entity_key.like(like))))
    return codes.yearly(f'POL-{year}', taken)


def _apply(p: AppraisalPolicy, d: dict) -> None:
    p.policy_name = d['policy_name'].strip()
    p.description = rich_text.clean(d.get('description'))
    p.appraisal_year = d['appraisal_year']
    p.self_weight = Decimal(str(d['self_weight']))
    p.l1_weight = Decimal(100) - p.self_weight                   # Data_Dictionary: system computes, never typed
    p.self_ext_max_days, p.l1_late_last_date = d['self_ext_max_days'], d['l1_late_last_date']
    p.goal_lock_days, p.goal_resubmit_days = d['goal_lock_days'], d['goal_resubmit_days']


def _set_campuses(db: Session, code: str, campuses: list[str]) -> None:
    db.execute(delete(AppraisalPolicyCampus).where(AppraisalPolicyCampus.policy_code == code))
    for c in sorted(set(campuses)):
        db.add(AppraisalPolicyCampus(policy_code=code, org_code=c))
    db.flush()


def _save_version(db: Session, actor: Actor, p: AppraisalPolicy, reason: str) -> None:
    p.updated_by, p.updated_at, p.change_reason = actor.emp_code, clock.now(db), reason
    db.add(AppraisalPolicyVersion(policy_code=p.policy_code, version=p.version, values=fields.values(db, p),
                                  change_reason=reason, saved_by=actor.emp_code, biz_date=clock.today(db), biz_at=clock.now(db)))
    db.flush()


def create(db: Session, actor: Actor, d: dict) -> dict:
    """New or clone (d['cloned_from']); always Inactive (BR-35.2), version 1 with a reason (BR-35.9); code made here (BR-35.11)."""
    if d.get('cloned_from'):
        actions.ensure(db, actor, acts.CLONE, get(db, d['cloned_from']), set())
    errors = rules.field_errors(db, d, creating=True)
    if errors:
        raise RuleError('BR-35.4', 'Chưa lưu được policy: ' + '; '.join(errors.values()), errors)
    p = AppraisalPolicy(policy_code=new_code(db, d['appraisal_year']), cloned_from=d.get('cloned_from') or None, created_by=actor.emp_code,
                        created_at=clock.now(db), updated_by=actor.emp_code, updated_at=clock.now(db),
                        change_reason=d['change_reason'].strip(), version=1)
    _apply(p, d)
    state_machine.transition(db, ENTITY, p, p.policy_code, 'create_or_clone_policy', actor, 'CHR', reason=d['change_reason'])
    db.add(p)
    db.flush()
    _set_campuses(db, p.policy_code, d['campuses'])
    _save_version(db, actor, p, d['change_reason'].strip())
    return detail_for_chr(db, actor, p.policy_code)


def update(db: Session, actor: Actor, code: str, d: dict) -> dict:
    """Save = one new version with a reason (BR-35.9); every check runs before anything is written."""
    p = get(db, code)
    actions.ensure(db, actor, acts.EDIT, p, set())
    old, new = fields.values(db, p), fields.from_input(d)
    code_of, errors = 'BR-35.4', rules.field_errors(db, d, creating=False)
    if not errors:
        errors = locks.lock_errors(db, p, old, new)
        code_of = ('BR-35.11' if 'appraisal_year' in errors else
                   'BR-35.10' if set(errors) & set(locks.GOAL_FIELDS) else 'BR-35.7')       # G4.2 recheck Nit; INC-5 vế BR-35.10
    if not errors and p.is_active == 'Y':
        dups = rules.duplicates(db, code, d['appraisal_year'], new['campuses'])
        errors, code_of = ({'campuses': rules.duplicate_message(dups)}, 'BR-35.3') if dups else ({}, code_of)
    if errors:
        raise RuleError(code_of, 'Chưa lưu được policy: ' + '; '.join(errors.values()), errors)
    if new == old:
        raise RuleError('BR-35.9', 'Không có thay đổi nào để lưu')
    _apply(p, d)
    _set_campuses(db, code, new['campuses'])
    p.version += 1
    _save_version(db, actor, p, d['change_reason'].strip())
    if old['goal_lock_days'] != new['goal_lock_days']:
        refresh_lock_dates(db, p)                                  # BR-35.6: lock dates of the fixed cycles follow
    return detail_for_chr(db, actor, code)


def toggle(db: Session, actor: Actor, code: str, active: bool) -> dict:
    p = get(db, code)
    actions.ensure(db, actor, acts.TOGGLE_ON if active else acts.TOGGLE_OFF, p, set())   # BR-35.3 / BR-35.8
    state_machine.transition(db, ENTITY, p, code, 'toggle_on' if active else 'toggle_off', actor, 'CHR')
    p.updated_by, p.updated_at = actor.emp_code, clock.now(db)     # an event, not a version (BR-35.9)
    db.flush()
    return detail_for_chr(db, actor, code)


def remove(db: Session, actor: Actor, code: str) -> None:
    p = get(db, code)
    actions.ensure(db, actor, acts.DELETE, p, set())               # BR-35.8
    state_machine.transition(db, ENTITY, p, code, 'delete_policy', actor, 'CHR')
    db.delete(p)
    db.flush()


def detail_for_chr(db: Session, actor: Actor, code: str) -> dict:
    return detail(db, actor, grants(actor, 'PM-10', 'R'), code)
