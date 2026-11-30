"""Buttons of the Year-End block, one Action each (core/actions.py), guarded by window.py:
- employee side (INC-7a): PM-18 self rating and Tổng kết (Employee CU on his own goal sheet, until Submit or the due date),
  PM-42 his files;
- L1 side (INC-7b): PM-28 L1 rating and Tổng kết (L1 CU on his team until Submit; a backup of an L1 who left also needs PM-27 X,
  BR-45.3), PM-43 his files, PM-21 nhận xét (part of the L1 rating);
- PM-22 the talk L1 ↔ HR (L1 team, Campus HR campus except goal sheets of a Campus HR, Corporate HR all; on his own goal sheet a
  person only has the Employee right, so nobody talks there, DR-29).
The names are those of the Mid-Year block so the page reuses its parts."""
from sqlalchemy.orm import Session

from app.core import clock
from app.core.actions import Action
from app.core.context import Actor
from app.core.permissions import Granted, grants
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.services.midyear import rater
from app.services.yearend import window


def _cycle(db: Session, gs: GoalSheet) -> AppraisalCycle:
    return db.get(AppraisalCycle, gs.cycle_id)


def _self_guard(db: Session, actor: Actor, g: Granted, gs: GoalSheet):
    return window.self_block(_cycle(db, gs), gs, clock.today(db))


def _l1_guard(db: Session, actor: Actor, g: Granted, gs: GoalSheet):
    if rater.acting_for(db, gs, actor.emp_code) and not grants(actor, 'PM-27', 'X'):
        return 'PM-27', 'Bạn không có quyền làm thay L1 đã nghỉ việc'
    c = _cycle(db, gs)
    return window.l1_block(c, gs, clock.today(db), window.l1_last(db, c))


def _talk_guard(db: Session, actor: Actor, g: Granted, gs: GoalSheet):
    return window.talk_block(_cycle(db, gs), gs)


SAVE_SELF = Action('save_self', 'PM-18', 'U', _self_guard, own_appraisal=True)
SUBMIT_SELF = Action('submit_self', 'PM-18', 'U', _self_guard, own_appraisal=True)
FILE_SELF = Action('file_self', 'PM-42', 'C', _self_guard, own_appraisal=True)
SAVE_L1 = Action('save_l1', 'PM-28', 'U', _l1_guard)
SUBMIT_L1 = Action('submit_l1', 'PM-28', 'U', _l1_guard)
FILE_L1 = Action('file_l1', 'PM-43', 'C', _l1_guard)
TALK = Action('talk_hr', 'PM-22', 'C', _talk_guard, own_appraisal=True)
ALL = [SAVE_SELF, SUBMIT_SELF, FILE_SELF, SAVE_L1, SUBMIT_L1, FILE_L1, TALK]
