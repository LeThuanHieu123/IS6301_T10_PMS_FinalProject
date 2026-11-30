"""Buttons of menu 3, one Action each (core/actions.py), guarded by the rule that can block them now. Menu 3 has no
Apply: the Campus HR presses Apply at menu 2.2 and the system gives goals (v19, decision 0022 B1). Rights:
PM-16 giao lại thủ công (Campus HR X on his campus except goal
sheets of a Campus HR; Corporate HR X only on goal sheets of a Campus HR, DR-29), PM-17 xem / nộp mục tiêu (Employee X
on his own goal sheet; L1, Campus HR, Corporate HR R), PM-23 gia hạn tự đánh giá Year-End (INC-7a,
services/yearend/extend_rules.py)."""
from sqlalchemy.orm import Session

from app.core import clock
from app.core.actions import Action
from app.core.context import Actor
from app.core.permissions import Granted, grants
from app.core.roles import campus_hr_codes
from app.core.scope import relations_to_goal_sheet
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.services.goal import build, cycles, match
from app.services.yearend.extend_rules import EXTEND


def relations(db: Session, actor: Actor, gs: GoalSheet) -> set[str]:
    return relations_to_goal_sheet(db, actor, gs.emp_code, gs.calibration_pool)


def readers(actor: Actor) -> list[Granted]:
    """Who may open goal sheets (PM-17): R for L1, Campus HR, Corporate HR; X (and so read) for the Employee."""
    return grants(actor, 'PM-17', 'R') + grants(actor, 'PM-17', 'X')


def _reassign_guard(db: Session, actor: Actor, g: Granted, gs: GoalSheet):
    if g.role == 'CHR' and gs.emp_code not in campus_hr_codes(db):
        return 'PM-16', f'Goal sheet này do Campus HR của {gs.calibration_pool} giao lại; Corporate HR giao lại goal sheet của Campus HR (DR-29)'
    if gs.status != 'Exception':
        return 'TR', f'Goal sheet đang {gs.status}: chỉ giao lại goal sheet Exception'
    if gs.exception_reason != match.MULTIPLE:
        return 'BR-14.2', ('Chưa có template: Corporate HR bổ sung chức danh vào template, rồi campus bấm Apply template đó ở '
                           'menu 2.2 thì hệ thống tự giao (decision 0022 B1)')
    return cycles.assign_block(db.get(AppraisalCycle, gs.cycle_id), clock.today(db))


def unviewed(db: Session, gs: GoalSheet) -> list[str]:
    """KPIs whose rubric the employee has not opened yet (BR-15.1; after a re-apply only the changed ones, decision 0020 B4)."""
    return [x.kpi_code for x in build.lines(db, gs) if x.rubric_viewed_at is None]


def _submit_guard(db: Session, actor: Actor, g: Granted, gs: GoalSheet):
    if gs.status != 'Assigned':
        return 'TR', f'Goal sheet đang {gs.status}: không Submit được'
    blocked = cycles.submit_block(db.get(AppraisalCycle, gs.cycle_id), clock.today(db))
    if blocked:
        return blocked
    left = unviewed(db, gs)
    if left:
        return 'BR-15.1', f'Mở rubric của {len(left)} KPI còn lại trước khi Submit: {", ".join(left)}'
    return None


REASSIGN = Action('reassign', 'PM-16', 'X', _reassign_guard)
SUBMIT = Action('submit', 'PM-17', 'X', _submit_guard, own_appraisal=True)
SHEET_ALL = [SUBMIT, REASSIGN, EXTEND]
