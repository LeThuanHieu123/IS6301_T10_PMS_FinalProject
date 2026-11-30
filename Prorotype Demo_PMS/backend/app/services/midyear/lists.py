"""Menu 5 Team Appraisal Review list and the goal sheet of menu 6 My Appraisal Rating & Review (brief INC-06 screens 1, 2).

- Menu 5 (role L1, PM-19 R/team): the goal sheets of the people the reader rates in the chosen cycle (his Active direct
  reports, plus those of an L1 who left that he backs up, with "Làm thay cho …", BR-45.2; never his own, BR-45.4).
  Cards (decision 0024 B3 style): Chờ tự đánh giá (Assigned, Goal Submitted), Chờ tôi đánh giá (MY Self-Rated), Đã đánh giá
  (L1 rating submitted), Mid-Year chưa hoàn tất (flag, shown only when there is one). Once the cycle reached Year-End the
  list follows the Year-End steps (round YE, brief INC-07 "INC-7b" screen 1): Chờ tự đánh giá (MY Completed), Chờ tôi đánh
  giá (YE Self-Rated / YE Self-Missing), Đã đánh giá (L1 submitted), Thiếu L1 rating (YE Manager-Missing, BR-44.3).
- Menu 6 (role Employee): the reader's own goal sheet of the chosen cycle (newest by default)."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core import stamps
from app.core.context import Actor
from app.core.scope import goal_sheet_filter
from app.core.visibility import YE_AFTER_L1
from app.data.config_tables import AppraisalCycle
from app.data.feedback_tables import Feedback
from app.data.goal_tables import GoalSheet
from app.data.org_tables import Designation, Employee
from app.services.cycle.options import cycle_options
from app.services.midyear import rater
from app.services.midyear.view_parts import at
from app.services.org.people import display_name
from app.services.yearend import l1_rating as ye_l1
from app.services.yearend import rating as ye_rating


def _codes(db: Session, cond) -> list[str]:
    q = (select(AppraisalCycle.cycle_code, AppraisalCycle.appraisal_year).join(GoalSheet, GoalSheet.cycle_id == AppraisalCycle.id)
         .where(cond).distinct())
    return [c for c, _ in sorted(db.execute(q).all(), key=lambda x: (-x[1], x[0]))]


YE_STAGES = ('Year-End', 'Normalization', 'Published', 'Closed')


def ye_card_of(gs: GoalSheet) -> str:
    if gs.status in YE_AFTER_L1:
        return 'done'
    if gs.status == 'YE Manager-Missing':
        return 'missing'
    if gs.status in ('YE Self-Rated', 'YE Self-Missing'):
        return 'waiting_me'
    return 'waiting_self' if gs.status == 'MY Completed' else 'other'


def card_of(gs: GoalSheet) -> str:
    if gs.my_l1_submitted_at is not None:
        return 'done'
    if gs.status == 'MY Self-Rated':
        return 'waiting_me'
    if gs.status in ('Assigned', 'Goal Submitted'):
        return 'waiting_self'
    return 'incomplete' if gs.my_incomplete == 'Y' else 'other'


def _row(db: Session, actor: Actor, gs: GoalSheet, talk: dict[str, int], ye: bool) -> dict:
    emp = db.get(Employee, gs.emp_code)
    d = db.get(Designation, emp.designation_code)
    gone = rater.acting_for(db, gs, actor.emp_code)
    return {'goal_sheet_id': gs.goal_sheet_id, 'cycle_code': gs.cycle_code, 'emp_code': gs.emp_code, 'full_name': emp.full_name,
            'designation': d.name_en if d else emp.designation_code, 'category': d.employee_category if d else 'Non-Academic',
            'org_code': gs.calibration_pool, 'acting_for': display_name(db, gone) if gone else None, 'status': gs.status,
            'my_incomplete': gs.my_incomplete == 'Y',
            'self_submitted_at': at(ye_rating.submitted_at(db, gs) if ye else gs.my_self_submitted_at),
            'l1_submitted_at': at(ye_l1.submitted_at(db, gs) if ye else gs.my_l1_submitted_at),
            'comments': talk.get(gs.goal_sheet_id, 0), 'card': ye_card_of(gs) if ye else card_of(gs),
            **stamps.out(db, gs)}


def team(db: Session, actor: Actor, cycle_code: str | None) -> dict:
    cond = goal_sheet_filter(db, actor, 'team')
    codes = _codes(db, cond)
    chosen = cycle_code if cycle_code in codes else (codes[0] if codes else None)
    rows, ye = [], False
    if chosen:
        sheets = list(db.scalars(select(GoalSheet).where(cond, GoalSheet.cycle_code == chosen).order_by(GoalSheet.emp_code)))
        ids = [g.goal_sheet_id for g in sheets]
        talk = dict(db.execute(select(Feedback.goal_sheet_id, func.count()).where(Feedback.goal_sheet_id.in_(ids), Feedback.phase == 'MY')
                               .group_by(Feedback.goal_sheet_id)).all()) if ids else {}
        stage = db.scalar(select(AppraisalCycle.status).join(GoalSheet, GoalSheet.cycle_id == AppraisalCycle.id)
                          .where(cond, GoalSheet.cycle_code == chosen).limit(1))
        ye = stage in YE_STAGES
        rows = [_row(db, actor, gs, talk, ye) for gs in sheets]
    return {'cycles': cycle_options(db, codes, actor.org_code), 'cycle': chosen, 'round': 'YE' if ye else 'MY', 'rows': rows}


def mine(db: Session, actor: Actor, cycle_code: str | None) -> dict:
    cond = GoalSheet.emp_code == actor.emp_code
    codes = _codes(db, cond)
    chosen = cycle_code if cycle_code in codes else (codes[0] if codes else None)
    gs = db.scalar(select(GoalSheet).where(cond, GoalSheet.cycle_code == chosen)) if chosen else None
    return {'cycles': cycle_options(db, codes, actor.org_code), 'cycle': chosen, 'goal_sheet_id': gs.goal_sheet_id if gs else None}
