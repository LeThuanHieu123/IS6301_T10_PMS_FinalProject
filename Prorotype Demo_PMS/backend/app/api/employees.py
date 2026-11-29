"""Menu 7.2 Employee Directory and the person panel of 7.1. Read only (HRMS data, Q-11); scope PM-02, DR-37."""
from typing import Literal

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.org_models import DirectoryOut, PanelOut
from app.core.permissions import Granted, require
from app.data.db import get_db
from app.services.org import directory

router = APIRouter(prefix='/api')


@router.get('/employees', response_model=DirectoryOut)
def list_employees(org: str | None = None, dept: str | None = None, designation: str | None = None,
                   category: str | None = None, status: Literal['Active', 'Inactive', 'all'] = 'Active',
                   has_account: bool | None = None, found: list[Granted] = Depends(require('PM-02', 'R')),
                   db: Session = Depends(get_db)):
    return directory.rows(db, found[0].actor, found, org=org, dept=dept, designation=designation, category=category,
                          status=status, has_account=has_account)


@router.get('/employees/{code}', response_model=PanelOut)
def employee_panel(code: str, found: list[Granted] = Depends(require('PM-02', 'R')), db: Session = Depends(get_db)):
    return directory.panel(db, found[0].actor, found, code)
