"""The "Gia hạn tự đánh giá" button of menu 3 (PM-23; BR-34.1, DR-29, DR-30), kept apart from extend.py so the buttons
of menu 3 (services/goal/goal_actions.py) can list it without importing the rest of Year-End.

- Campus HR: X on goal sheets of his campus, never on a goal sheet of a Campus HR (scope.relations_to_goal_sheet drops
  'campus' there; his own goal sheet gives only the Employee right, which has no X).
- Corporate HR: X only on goal sheets of a Campus HR (PM-23 "X chỉ với goal sheet của Campus HR", DR-29).
- Only a goal sheet still waiting for its Year-End self rating (MY Completed), in stage Year-End, whose due date has not
  passed yet and has not reached the last date allowed (self_ext_max_days working days after 31/10)."""
from sqlalchemy.orm import Session

from app.core import clock
from app.core.actions import Action
from app.core.context import Actor
from app.core.permissions import Granted
from app.core.roles import campus_hr_codes
from app.core.status_label import label
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.services.yearend import window


def _guard(db: Session, actor: Actor, g: Granted, gs: GoalSheet):
    if g.role == 'CHR' and gs.emp_code not in campus_hr_codes(db):
        return 'PM-23', f'Goal sheet này do Campus HR của {gs.calibration_pool} gia hạn; Corporate HR gia hạn goal sheet của Campus HR (DR-29)'
    c = db.get(AppraisalCycle, gs.cycle_id)
    if c.status != window.OPEN:
        return 'BR-34.1', f'Gia hạn tự đánh giá Year-End chỉ trong giai đoạn Year-End (từ {window.d(c.ye_start_date)})'
    if gs.status != 'MY Completed':
        return 'TR', f'Goal sheet đang {label(gs.status)}: không còn chờ tự đánh giá Year-End nên không gia hạn'
    due = window.due(c, gs)
    if clock.today(db) > due:
        return 'BR-34.1', f'Hạn tự đánh giá {window.d(due)} đã qua: không gia hạn được (DR-30)'
    last = window.last_due(db, c)
    if due >= last:
        return 'BR-34.1', f'Đã gia hạn tới ngày muộn nhất {window.d(last)} theo Appraisal Policy (DR-30)'
    return None


EXTEND = Action('extend_ye_self', 'PM-23', 'X', _guard, own_appraisal=True)   # own goal sheet: Employee right only (DR-29)
