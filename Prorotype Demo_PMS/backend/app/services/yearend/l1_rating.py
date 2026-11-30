"""SP7 L1 rating Year-End (docx 4.9; brief INC-07 "INC-7b" AC-b1 - AC-b3). Same flow as the Mid-Year L1 rating
(services/midyear/rating.py: Lưu nháp writes the lines; Submit needs an achievement and a level on every KPI, BR-19.1, and a
nhận xét where the level differs from the suggestion, DR-18, DR-22), with the Year-End L1 side (Achievement (Manager) on the
full-year target, BR-17.5; nhận xét YE-L1, PM-21). On Submit:
- YE Self-Rated / YE Self-Missing → YE Manager-Rated (submit_ye_l1); who really submitted is kept (ye_l1_submitted_by, and the
  L1 he acts for in the audit log: backup, BR-45.3; new L1, BR-29.3); the L1 side locks (BR-37.3);
- the system task Calculate Score pre Normalization runs at once (BR-32.3): scores stored, → Pre-Normalized (scoring.py);
- a Submit after 01/12 (cycle already in normalization) tells Corporate HR there is somebody new in the pool (BR-32.7, DR-26),
  with the one type of 8.4 for that (NORMALIZATION_START)."""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, state_machine
from app.core.context import Actor
from app.core.errors import RuleError
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.system_tables import AuditLog
from app.services.access.hr_people import corporate_hr_for_campus
from app.services.goal.submit import check_revision
from app.services.midyear import my_actions, rater
from app.services.midyear import rating as shared
from app.services.notify.send import notify
from app.services.yearend import scoring
from app.services.yearend.sides import L1

ENTITY = 'Goal Sheet'


def save(db: Session, actor: Actor, gs: GoalSheet, rev: int | None, rows: list[dict]) -> None:
    shared.save(db, actor, gs, L1, rev, rows)


def suggest(db: Session, actor: Actor, gs: GoalSheet, kpi_code: str, raw) -> dict:
    return shared.suggest(db, actor, gs, L1, kpi_code, raw)


def submit(db: Session, actor: Actor, gs: GoalSheet, rev: int | None, rows: list[dict]) -> None:
    check_revision(gs, rev)
    actions.ensure(db, actor, L1.submit, gs, my_actions.relations(db, actor, gs))
    shared.apply_rows(db, actor, gs, L1, rows)
    code, fields = shared.missing(db, gs, L1)
    if code:
        raise RuleError(code, f'Chưa Submit được: {len(fields)} KPI cần bổ sung', fields)
    acting = rater.acting_for(db, gs, actor.emp_code)
    state_machine.transition(db, ENTITY, gs, gs.goal_sheet_id, L1.event, actor, L1.role, on_behalf_of=acting)
    gs.ye_l1_submitted_by = actor.emp_code
    scoring.calculate(db, gs)
    c = db.get(AppraisalCycle, gs.cycle_id)
    if c.status == 'Normalization':
        notify(db, 'NORMALIZATION_START', corporate_hr_for_campus(db, c.org_code), {'chu kỳ': c.cycle_code, 'campus': c.org_code},
               link='/normalization')
    gs.revision += 1
    db.flush()


def submitted_at(db: Session, gs: GoalSheet) -> dt.datetime | None:
    """When the L1 submitted his Year-End rating (audit log of submit_ye_l1; no column, as the self side, brief INC-07)."""
    return db.scalar(select(AuditLog.biz_at).where(AuditLog.entity == ENTITY, AuditLog.entity_key == gs.goal_sheet_id,
                                                   AuditLog.event == L1.event).order_by(AuditLog.id.desc()).limit(1))
