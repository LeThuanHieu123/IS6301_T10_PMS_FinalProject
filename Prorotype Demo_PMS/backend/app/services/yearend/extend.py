"""Gia hạn tự đánh giá Year-End (menu 3; PM-23, BR-34.1, DR-29, DR-30; brief INC-07 "INC-7a" AC-a6). Who and when:
extend_rules.py. The new date must be after the current due date and at most self_ext_max_days working days after the date
of the cycle (31/10 → 06/11/2026 with POL-2026), counted from 31/10 whatever the number of extensions; a reason is required.
The goal sheet keeps the last extension (self_due_date, self_ext_reason, self_ext_by); every extension is a line of the
audit log (event extend_ye_self) with the old date, the new date and the reason, shown in the History tab."""
import datetime as dt

from sqlalchemy.orm import Session

from app.core import actions, audit, clock
from app.core.context import Actor
from app.core.errors import RuleError
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.services.goal import goal_actions
from app.services.goal.submit import check_revision
from app.services.yearend import reminders, window
from app.services.yearend.extend_rules import EXTEND

MAX_LEN = 1000


def extend(db: Session, actor: Actor, gs: GoalSheet, rev: int | None, raw_date: str | None, reason: str | None) -> None:
    check_revision(gs, rev)
    g = actions.ensure(db, actor, EXTEND, gs, goal_actions.relations(db, actor, gs))
    why = (reason or '').strip()
    if not why:
        raise RuleError('BR-34.1', 'Ghi lý do gia hạn', {'reason': 'Bắt buộc ghi lý do'})
    if len(why) > MAX_LEN:
        raise RuleError('VALIDATION', 'Lý do tối đa 1.000 chữ', {'reason': 'Tối đa 1.000 chữ'})
    try:
        new = dt.date.fromisoformat(raw_date or '')
    except ValueError:
        raise RuleError('VALIDATION', 'Chọn hạn mới', {'due_date': 'Chọn ngày'}) from None
    c = db.get(AppraisalCycle, gs.cycle_id)
    cur, last = window.due(c, gs), window.last_due(db, c)
    if new <= cur:
        raise RuleError('BR-34.1', f'Hạn mới phải sau hạn hiện tại {window.d(cur)}', {'due_date': f'Sau {window.d(cur)}'})
    if new > last:
        n = window.working_days(c.ye_self_due, last)
        raise RuleError('BR-34.1', f'Gia hạn tối đa {n} ngày làm việc sau {window.d(c.ye_self_due)}: muộn nhất {window.d(last)} (DR-30)',
                        {'due_date': f'Muộn nhất {window.d(last)}'})
    gs.self_due_date, gs.self_ext_reason, gs.self_ext_by = new, why, actor.emp_code
    reminders.after_extension(db, gs, cur, new, clock.today(db))
    audit.log(db, entity='Goal Sheet', key=gs.goal_sheet_id, event='extend_ye_self', actor=actor, actor_role=g.role,
              from_status=gs.status, to_status=gs.status,
              reason=f'Hạn tự đánh giá Year-End {window.d(cur)} → {window.d(new)}: {why}')
    gs.revision += 1
    db.flush()
