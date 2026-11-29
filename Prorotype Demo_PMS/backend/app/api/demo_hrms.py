"""Demo tools: HRMS mock (only in demo mode). Ready-made change sets for TS-33 and a small change form."""
from typing import Literal

from fastapi import Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.demo_guard import demo_router
from app.core.auth import current_actor
from app.core.context import Actor
from app.data.db import get_db
from app.services.hrms_mock import apply, changesets

router = demo_router()


class ChangeSetOut(BaseModel):
    id: str
    title: str
    description: str
    applied: bool


class Change(BaseModel):
    emp_code: str
    field: str
    old_value: str | None
    new_value: str | None


class ChangeResult(BaseModel):
    changes: list[Change]
    locked_accounts: list[str]


class EmployeeChangeIn(BaseModel):
    emp_code: str
    status: Literal['Active', 'Inactive'] | None = None
    reports_to: str | None = None       # None = unchanged; '' = no Reports To


class LogRow(Change):
    id: int
    changeset: str
    biz_date: str
    source: str


@router.get('/hrms/changesets', response_model=list[ChangeSetOut])
def list_changesets(_: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    return changesets.list_sets(db)


@router.post('/hrms/changesets/{set_id}', response_model=ChangeResult)
def run_changeset(set_id: str, _: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    return changesets.run(db, set_id)


@router.post('/hrms/employee-change', response_model=ChangeResult)
def employee_change(data: EmployeeChangeIn, _: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    return apply.form_change(db, data.emp_code, data.status, data.reports_to)


@router.get('/hrms/log', response_model=list[LogRow])
def hrms_log(_: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    return apply.recent(db)
