"""Chuẩn hóa = choose a level for the whole pool or for one person (PM-33; BR-23.1, BR-23.2, BR-24.1, BR-24.2, BR-32.4,
BR-22.1; statuses.yaml Normalization Record and Goal Sheet). One command:
1. the record: none yet → choose_level (→ Draft, round 1); Applied → redo (→ Draft, round + 1, level and reason overwritten);
   every round goes to the audit log with its level and reason (lịch sử chuẩn hóa);
2. at once the system task Re-Calculate Rating Score: record Draft → Applied; each goal sheet it covers Pre-Normalized /
   Normalized → Normalized with norm_pct, final_score = MIN(10, MAX(1, pre × (1 + %))), final_level. Always from the
   score before normalization (never stacked). A pool level covers every member without a level of his own (BR-23.2),
   the late entries too (DR-25: that is how Corporate HR gives them a level)."""
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core import actions, state_machine
from app.core.context import SYSTEM, Actor
from app.core.errors import RuleError
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.norm_tables import NormalizationRecord
from app.services.normalization import board as B
from app.services.normalization import calc, settings
from app.services.normalization import pool as P
from app.services.normalization.actions import APPLY_PERSON, APPLY_POOL

RECORD, SHEET = 'Normalization Record', 'Goal Sheet'
MAX_REASON = 500


def check_reason(text: str | None) -> str:
    """BR-24.2: a level always has its reason (≤ 500); also the reason of No Change typed when publishing (publish.py)."""
    r = (text or '').strip()
    if not r:
        raise RuleError('BR-24.2', 'Chuẩn hóa phải ghi lý do', {'reason': 'Nhập lý do'})
    if len(r) > MAX_REASON:
        raise RuleError('BR-24.2', f'Lý do tối đa {MAX_REASON} chữ', {'reason': f'Tối đa {MAX_REASON} chữ'})
    return r


def recalc(db: Session, gs: GoalSheet, pct: Decimal) -> None:
    """System task Re-Calculate Rating Score on one goal sheet (BR-32.4, BR-22.1)."""
    gs.norm_pct = pct
    gs.final_score = calc.post_norm(gs.pre_norm_score, pct)
    gs.final_level = calc.final_level(gs.final_score)
    state_machine.transition(db, SHEET, gs, gs.goal_sheet_id, 'recalculate_rating_score', SYSTEM, 'SYS')
    gs.revision += 1


def record_key(c: AppraisalCycle, scope: str, target: str) -> str:
    """Audit key of a Normalization Record: cycle id / scope / pool or person (stable before the row has its norm_id)."""
    return f'{c.id}/{scope}/{target}'


def _record(db: Session, actor: Actor, c: AppraisalCycle, scope: str, target: str, code: str, reason: str,
            suggested: str | None) -> NormalizationRecord:
    rec = (P.pool_record(db, c) if scope == P.POOL else P.person_records(db, c).get(target))
    new = rec is None
    if new:
        rec = NormalizationRecord(cycle_id=c.id, cycle_code=c.cycle_code, scope_type=scope, pool_or_emp=target, round_no=1)
    else:
        rec.round_no += 1
    rec.level_code, rec.reason, rec.applied_by, rec.suggested_level = code, reason, actor.emp_code, suggested
    lv = settings.level(db, code)
    note = f'Vòng {rec.round_no} · {lv.level_code} {lv.name} ({lv.pct * 100:+.0f}%): {reason}'
    key = record_key(c, scope, target)
    state_machine.transition(db, RECORD, rec, key, 'choose_level' if new else 'redo', actor, 'CHR', reason=note)
    state_machine.transition(db, RECORD, rec, key, 'recalculate_rating_score', SYSTEM, 'SYS')
    if new:
        db.add(rec)
    return rec


def apply_pool(db: Session, actor: Actor, c: AppraisalCycle, code: str | None, reason: str | None, rev: int | None = None) -> None:
    actions.ensure(db, actor, APPLY_POOL, c, set())
    P.check_revision(db, c, rev)
    lv, why = settings.level(db, code), check_reason(reason)
    s = B.numbers(db, c)['suggested']
    _record(db, actor, c, P.POOL, c.org_code, lv.level_code, why, calc.level_code_of(s) if s is not None else None)
    own = P.person_records(db, c)
    for gs in P.members(db, c):
        if gs.emp_code not in own and gs.status in P.IN_POOL:
            recalc(db, gs, lv.pct)
    db.flush()


def apply_person(db: Session, actor: Actor, gs: GoalSheet, code: str | None, reason: str | None,
                 rev: int | None = None) -> AppraisalCycle:
    c = P.cycle(db, gs.cycle_id)
    actions.ensure(db, actor, APPLY_PERSON, c, set())
    P.check_revision(db, c, rev)
    if gs.goal_sheet_id not in {x.goal_sheet_id for x in P.members(db, c)} or gs.status not in P.IN_POOL:
        raise RuleError('BR-19.2', f'{gs.emp_code} không ở trong chuẩn hóa của campus {c.org_code}: chưa có L1 rating Submit hoặc đã nghỉ việc')
    lv, why = settings.level(db, code), check_reason(reason)
    _record(db, actor, c, P.PERSON, gs.emp_code, lv.level_code, why, None)
    recalc(db, gs, lv.pct)
    db.flush()
    return c
