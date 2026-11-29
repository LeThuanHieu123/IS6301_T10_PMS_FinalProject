"""Menu 8.1 Appraisal Policy (PM-10): Corporate HR creates / edits / clones / switches / deletes; Campus HR reads
the policies of his campus (BR-35.1). Rules live in services/policy."""
import datetime as dt
from decimal import Decimal

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.stamp_models import Stamps
from app.core.permissions import Granted, require
from app.data.db import get_db
from app.services.policy import history, policies

router = APIRouter(prefix='/api')


class PolicyIn(BaseModel):
    """Every field optional on purpose: a missing value is a BR-35.4 message under its input, not a 422."""
    policy_name: str | None = None
    description: str | None = None
    appraisal_year: int | None = None
    campuses: list[str] = []
    self_weight: Decimal | None = None
    self_ext_max_days: int | None = None
    l1_late_last_date: dt.date | None = None
    goal_lock_days: int | None = None
    goal_resubmit_days: int | None = None
    cloned_from: str | None = None          # create = clone of this policy
    change_reason: str | None = None


class ToggleIn(BaseModel):
    active: bool


class PolicyRow(Stamps):
    policy_code: str
    policy_name: str
    appraisal_year: int
    campuses: list[str]
    self_weight: int
    l1_weight: int
    status: str
    created_by: str
    updated_by: str
    updated_at: str
    version: int
    allowed_actions: list[str]
    blocked: dict[str, str]


class PolicyList(BaseModel):
    rows: list[PolicyRow]
    can_create: bool


class CycleRef(BaseModel):
    id: int
    cycle_code: str
    org_code: str
    status: str


class PolicyDetail(PolicyRow):
    description: str | None
    self_ext_max_days: int
    l1_late_last_date: str
    goal_lock_days: int
    goal_resubmit_days: int
    cloned_from: str | None
    change_reason: str
    locked_fields: dict[str, str]
    fixed_campuses: list[str]
    cycles: list[CycleRef]


class Change(BaseModel):
    field: str
    label: str
    old: object = None
    new: object = None


class HistoryRow(BaseModel):
    kind: str                     # version | event
    version: int | None
    by: str
    biz_date: str
    at: str
    reason: str | None
    event: str | None
    changes: list[Change]


@router.get('/policies', response_model=PolicyList)
def list_policies(found: list[Granted] = Depends(require('PM-10', 'R')), db: Session = Depends(get_db)):
    return policies.list_policies(db, found[0].actor, found)


@router.get('/policies/{code}', response_model=PolicyDetail)
def get_policy(code: str, found: list[Granted] = Depends(require('PM-10', 'R')), db: Session = Depends(get_db)):
    return policies.detail(db, found[0].actor, found, code)


@router.get('/policies/{code}/history', response_model=list[HistoryRow])
def get_history(code: str, found: list[Granted] = Depends(require('PM-10', 'R')), db: Session = Depends(get_db)):
    policies.detail(db, found[0].actor, found, code)                     # same visibility as the detail (BR-35.1)
    return history.history(db, code)


@router.post('/policies', response_model=PolicyDetail)
def create_policy(data: PolicyIn, found: list[Granted] = Depends(require('PM-10', 'C')), db: Session = Depends(get_db)):
    return policies.create(db, found[0].actor, data.model_dump())


@router.put('/policies/{code}', response_model=PolicyDetail)
def save_policy(code: str, data: PolicyIn, found: list[Granted] = Depends(require('PM-10', 'U')), db: Session = Depends(get_db)):
    return policies.update(db, found[0].actor, code, data.model_dump())


@router.post('/policies/{code}/toggle', response_model=PolicyDetail)
def toggle_policy(code: str, data: ToggleIn, found: list[Granted] = Depends(require('PM-10', 'U')), db: Session = Depends(get_db)):
    return policies.toggle(db, found[0].actor, code, data.active)


@router.delete('/policies/{code}')
def delete_policy(code: str, found: list[Granted] = Depends(require('PM-10', 'U')), db: Session = Depends(get_db)):
    policies.remove(db, found[0].actor, code)
    return {'deleted': code}
