"""Menu 5 Team Appraisal Review (role L1, PM-19 R/team) and menu 6 My Appraisal Rating & Review (role Employee,
PM-18) entry points (INC-6, brief INC-06 screens 1, 2). The Mid-Year block itself comes from api/midyear.py."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.midyear_models import MyAppraisal, TeamList
from app.core.errors import Forbidden
from app.core.permissions import Granted, require
from app.data.db import get_db
from app.services.midyear import lists

router = APIRouter(prefix='/api')


@router.get('/team-review', response_model=TeamList)
def team_review(cycle: str | None = None, found: list[Granted] = Depends(require('PM-19', 'R')), db: Session = Depends(get_db)):
    actor = found[0].actor
    if not any(g.role == 'L1' for g in found):
        raise Forbidden('PM-19', 'Menu 5 dành cho L1 Manager (và backup làm thay L1 đã nghỉ việc)')
    return lists.team(db, actor, cycle)


@router.get('/my-appraisal', response_model=MyAppraisal)
def my_appraisal(cycle: str | None = None, found: list[Granted] = Depends(require('PM-18', 'U')), db: Session = Depends(get_db)):
    return lists.mine(db, found[0].actor, cycle)
