"""Buttons of the Mid-Year block, one Action each (core/actions.py), guarded by the window (window.py). Rights:
PM-18 self rating (Employee CU on his own goal sheet), PM-42 / PM-43 files of each side, PM-28 L1 rating (L1 CU on his
team; a backup also needs PM-27 X), PM-20 comment (Employee self, L1 team, Campus HR campus except goal sheets of a
Campus HR, Corporate HR all; on his own goal sheet a person only has the Employee right, DR-29)."""
from sqlalchemy.orm import Session

from app.core import clock
from app.core.actions import Action
from app.core.context import Actor
from app.core.permissions import Granted, grants
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.services.goal import goal_actions
from app.services.midyear import rater, window

ROLE_NAME = {'EMP': 'Employee', 'L1': 'L1 Manager', 'CAHR': 'Campus HR', 'CHR': 'Corporate HR'}


def relations(db: Session, actor: Actor, gs: GoalSheet) -> set[str]:
    return goal_actions.relations(db, actor, gs)


def _cycle(db: Session, gs: GoalSheet) -> AppraisalCycle:
    return db.get(AppraisalCycle, gs.cycle_id)


def _self_guard(db: Session, actor: Actor, g: Granted, gs: GoalSheet):
    return window.self_block(_cycle(db, gs), gs, clock.today(db))


def _l1_guard(db: Session, actor: Actor, g: Granted, gs: GoalSheet):
    if rater.acting_for(db, gs, actor.emp_code) and not grants(actor, 'PM-27', 'X'):
        return 'PM-27', 'Bạn không có quyền làm thay L1 đã nghỉ việc'
    return window.l1_block(_cycle(db, gs), gs, clock.today(db))


def _comment_guard(db: Session, actor: Actor, g: Granted, gs: GoalSheet):
    return window.comment_block(_cycle(db, gs), gs)


SAVE_SELF = Action('save_self', 'PM-18', 'U', _self_guard, own_appraisal=True)
SUBMIT_SELF = Action('submit_self', 'PM-18', 'U', _self_guard, own_appraisal=True)
FILE_SELF = Action('file_self', 'PM-42', 'C', _self_guard, own_appraisal=True)
SAVE_L1 = Action('save_l1', 'PM-28', 'U', _l1_guard)
SUBMIT_L1 = Action('submit_l1', 'PM-28', 'U', _l1_guard)
FILE_L1 = Action('file_l1', 'PM-43', 'C', _l1_guard)
COMMENT = Action('comment', 'PM-20', 'C', _comment_guard, own_appraisal=True)   # own goal sheet: Employee right only
ALL = [SAVE_SELF, SUBMIT_SELF, FILE_SELF, SAVE_L1, SUBMIT_L1, FILE_L1, COMMENT]
SIDE_ACTIONS = {'Employee': (SAVE_SELF, SUBMIT_SELF, FILE_SELF), 'L1': (SAVE_L1, SUBMIT_L1, FILE_L1)}
