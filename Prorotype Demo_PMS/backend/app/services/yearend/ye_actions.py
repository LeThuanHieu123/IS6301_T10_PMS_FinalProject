"""Buttons of the Year-End block, employee side (INC-7a), one Action each (core/actions.py), guarded by window.py:
PM-18 self rating and Tổng kết (Employee CU on his own goal sheet, until Submit or the due date), PM-42 his files.
The names are those of the Mid-Year block so the page reuses its parts; the L1 actions come with INC-7b."""
from sqlalchemy.orm import Session

from app.core import clock
from app.core.actions import Action
from app.core.context import Actor
from app.core.permissions import Granted
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.services.yearend import window


def _self_guard(db: Session, actor: Actor, g: Granted, gs: GoalSheet):
    return window.self_block(db.get(AppraisalCycle, gs.cycle_id), gs, clock.today(db))


SAVE_SELF = Action('save_self', 'PM-18', 'U', _self_guard, own_appraisal=True)
SUBMIT_SELF = Action('submit_self', 'PM-18', 'U', _self_guard, own_appraisal=True)
FILE_SELF = Action('file_self', 'PM-42', 'C', _self_guard, own_appraisal=True)
ALL = [SAVE_SELF, SUBMIT_SELF, FILE_SELF]
