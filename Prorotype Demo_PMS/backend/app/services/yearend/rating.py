"""SP7 self rating Year-End (docx 4.9; brief INC-07 "INC-7a" AC-a2, AC-a3). Same flow as the Mid-Year self rating
(services/midyear/rating.py: Lưu nháp writes the lines; Submit needs an achievement and a level on every KPI, BR-19.1, and
a nhận xét where the level differs from the suggestion, DR-18, DR-22), with the Year-End side (progress on the full-year
target, BR-17.5; nhận xét YE-SELF). On Submit:
- MY Completed → YE Self-Rated (submit_ye_self), the employee side locks (DR-11);
- the L1 box of a Manual KPI gets the employee's number unless the L1 typed his own (BR-18.2);
- the person rating is told (YE_SELF_SUBMITTED, BR-32.6)."""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, state_machine
from app.core.context import Actor
from app.core.errors import RuleError
from app.data.goal_tables import GoalSheet
from app.data.system_tables import AuditLog
from app.services.goal import build
from app.services.goal.submit import check_revision
from app.services.midyear import my_actions, rater
from app.services.midyear import rating as shared
from app.services.notify.send import notify
from app.services.org.people import display_name
from app.services.yearend.sides import SELF

ENTITY = 'Goal Sheet'


def save(db: Session, actor: Actor, gs: GoalSheet, rev: int | None, rows: list[dict]) -> None:
    shared.save(db, actor, gs, SELF, rev, rows)


def suggest(db: Session, actor: Actor, gs: GoalSheet, kpi_code: str, raw) -> dict:
    return shared.suggest(db, actor, gs, SELF, kpi_code, raw)


def submit(db: Session, actor: Actor, gs: GoalSheet, rev: int | None, rows: list[dict]) -> None:
    check_revision(gs, rev)
    actions.ensure(db, actor, SELF.submit, gs, my_actions.relations(db, actor, gs))
    shared.apply_rows(db, actor, gs, SELF, rows)
    code, fields = shared.missing(db, gs, SELF)
    if code:
        raise RuleError(code, f'Chưa Submit được: {len(fields)} KPI cần bổ sung', fields)
    state_machine.transition(db, ENTITY, gs, gs.goal_sheet_id, SELF.event, actor, SELF.role)
    for line in build.lines(db, gs):                      # BR-18.2: Manual KPI → the L1 box starts with the employee's number
        if line.auto_rating != 'Y' and line.ye_l1_ach_edited != 'Y':
            line.ye_l1_achievement = line.ye_self_achievement
    who, _ = rater.rater_of(db, gs)
    notify(db, 'YE_SELF_SUBMITTED', [who] if who else [], {'nhân viên': display_name(db, gs.emp_code), 'chu kỳ': gs.cycle_code},
           f'/team-review/{gs.goal_sheet_id}')
    gs.revision += 1
    db.flush()


def submitted_at(db: Session, gs: GoalSheet) -> dt.datetime | None:
    """When the employee submitted his Year-End self rating (audit log of submit_ye_self; no column, brief INC-07)."""
    return db.scalar(select(AuditLog.biz_at).where(AuditLog.entity == ENTITY, AuditLog.entity_key == gs.goal_sheet_id,
                                                   AuditLog.event == SELF.event).order_by(AuditLog.id.desc()).limit(1))
