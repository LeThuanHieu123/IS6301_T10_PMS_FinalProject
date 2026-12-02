"""Menu 8.2 Appraisal Cycle (PM-09): Campus HR creates / clones / edits / activates the cycles of his campus, Corporate HR
the cycles of every campus (DR-45). Codes are made by the system (DR-44). Rules live in services/cycle."""
import datetime as dt

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.stamp_models import Stamps
from app.core.permissions import Granted, grants, require
from app.data.db import get_db
from app.services.cycle import activate, close, cycles, history

router = APIRouter(prefix='/api')


class CycleIn(BaseModel):
    """Optional fields on purpose: a missing date is a message under its input, not a 422."""
    clone_from_id: int | None = None
    org_code: str | None = None             # Corporate HR, new cycle: the campus (DR-45); else ignored
    cycle_name: str | None = None
    description: str | None = None          # rich text, CR-015 mục 4
    start_date: dt.date | None = None
    goal_deadline: dt.date | None = None
    my_start_date: dt.date | None = None
    my_self_due: dt.date | None = None
    my_l1_due: dt.date | None = None
    my_close_date: dt.date | None = None
    ye_start_date: dt.date | None = None
    ye_self_due: dt.date | None = None
    ye_l1_due: dt.date | None = None
    norm_start: dt.date | None = None
    publish_start: dt.date | None = None
    end_date: dt.date | None = None


class CycleRow(Stamps):
    id: int
    cycle_code: str
    cycle_name: str
    description: str | None
    org_code: str
    org_name: str
    appraisal_year: int
    start_date: str
    end_date: str
    policy_code: str | None
    my_start_date: str
    goal_lock_date: str | None
    status: str
    cloned_from: str | None
    allowed_actions: list[str]
    blocked: dict[str, str]                 # action -> why it is not possible now (DR-41)


class CycleList(BaseModel):
    rows: list[CycleRow]
    can_create: bool


class FixedPolicy(BaseModel):
    policy_code: str
    policy_name: str
    fixed_at: str
    self_weight: int
    l1_weight: int
    self_ext_max_days: int
    l1_late_last_date: str
    goal_lock_days: int
    goal_resubmit_days: int


class CycleDetail(CycleRow):
    goal_deadline: str
    my_self_due: str
    my_l1_due: str
    my_close_date: str
    ye_start_date: str
    ye_self_due: str
    ye_l1_due: str
    norm_start: str
    publish_start: str
    last_adjust_date: str | None
    policy: FixedPolicy | None
    warnings: list[str]
    editable_fields: list[str]


class CycleEvent(BaseModel):
    event: str
    from_status: str | None
    to_status: str | None
    by: str
    biz_date: str
    reason: str | None


@router.get('/cycles', response_model=CycleList)
def list_cycles(found: list[Granted] = Depends(require('PM-09', 'R')), db: Session = Depends(get_db)):
    return cycles.list_cycles(db, found[0].actor, found)


@router.get('/cycles/{cycle_id}', response_model=CycleDetail)
def get_cycle(cycle_id: int, found: list[Granted] = Depends(require('PM-09', 'R')), db: Session = Depends(get_db)):
    return cycles.detail(db, found[0].actor, found, cycle_id)


@router.get('/cycles/{cycle_id}/history', response_model=list[CycleEvent])
def get_history(cycle_id: int, found: list[Granted] = Depends(require('PM-09', 'R')), db: Session = Depends(get_db)):
    return history.history(db, cycles.get(db, found[0].actor, found, cycle_id))


@router.get('/cycles/{cycle_id}/clone-preview', response_model=CycleIn)
def clone_preview(cycle_id: int, year: int, found: list[Granted] = Depends(require('PM-09', 'C')), db: Session = Depends(get_db)):
    return cycles.clone_preview(db, found[0].actor, found, cycle_id, year)


@router.post('/cycles', response_model=CycleDetail)
def create_cycle(data: CycleIn, found: list[Granted] = Depends(require('PM-09', 'C')), db: Session = Depends(get_db)):
    return cycles.create(db, found[0].actor, found, data.model_dump())


@router.put('/cycles/{cycle_id}', response_model=CycleDetail)
def save_cycle(cycle_id: int, data: CycleIn, found: list[Granted] = Depends(require('PM-09', 'U')), db: Session = Depends(get_db)):
    return cycles.update(db, found[0].actor, found, cycle_id, data.model_dump())


@router.post('/cycles/{cycle_id}/activate', response_model=CycleDetail)
def activate_cycle(cycle_id: int, found: list[Granted] = Depends(require('PM-09', 'U')), db: Session = Depends(get_db)):
    try:
        return activate.activate(db, found[0].actor, found, cycle_id)
    except activate.ActivationRefused:
        db.commit()            # keep the CYCLE_NO_POLICY notification to Corporate HR; nothing else was written (TS-21.2)
        raise


@router.post('/cycles/{cycle_id}/close', response_model=CycleDetail)
def close_cycle(cycle_id: int, found: list[Granted] = Depends(require('PM-41', 'X')), db: Session = Depends(get_db)):
    """Đóng chu kỳ (PM-41, Q-06): Corporate HR, a Published cycle → Closed."""
    actor = found[0].actor
    c = cycles.get(db, actor, found, cycle_id)
    close.close(db, actor, c, cycles.relations(db, actor, c.org_code))
    return cycles.detail(db, actor, grants(actor, 'PM-09', 'R'), cycle_id)
