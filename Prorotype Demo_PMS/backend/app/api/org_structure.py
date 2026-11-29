"""Menu 7.1 Org Structure: overview (everyone), org chart (PM-02 scope), departments, designations, PMS eligible (PM-40).
No route creates or edits a department, a designation or an employee: that data comes from HRMS (Q-11)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.org_models import ChartOut, DepartmentOut, DesignationOut, EligibleIn, OverviewOut
from app.core.auth import current_actor
from app.core.context import Actor
from app.core.permissions import Granted, grants, require
from app.data.db import get_db
from app.services.org import designations, org_chart, overview

router = APIRouter(prefix='/api')


@router.get('/org-units', response_model=OverviewOut)
def org_units(actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    """PM-01: every signed-in user, also without any role (DR-32)."""
    return {'units': overview.overview(db, actor, grants(actor, 'PM-02', 'R'))}


@router.get('/org-chart', response_model=ChartOut)
def get_org_chart(org: str, dept: str | None = None, found: list[Granted] = Depends(require('PM-02', 'R')),
                  db: Session = Depends(get_db)):
    return org_chart.chart(db, found[0].actor, found, org, dept)


@router.get('/departments', response_model=list[DepartmentOut])
def get_departments(_: list[Granted] = Depends(require('PM-02', 'R')), db: Session = Depends(get_db)):
    return designations.departments(db)


@router.get('/designations', response_model=list[DesignationOut])
def get_designations(found: list[Granted] = Depends(require('PM-02', 'R')), db: Session = Depends(get_db)):
    return designations.designations(db, found[0].actor)


@router.patch('/designations/{code}/pms-eligible', response_model=DesignationOut)
def set_pms_eligible(code: str, data: EligibleIn, found: list[Granted] = Depends(require('PM-40', 'U')),
                     db: Session = Depends(get_db)):
    return designations.set_pms_eligible(db, found[0].actor, code, data.pms_eligible)
