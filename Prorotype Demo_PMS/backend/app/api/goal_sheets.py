"""Menu 3 Employee Goal Setting (INC-5): list and open goal sheets (PM-17), giao lại thủ công one row or several
(PM-16), open a rubric and Submit (PM-17, BR-15). No Apply here: the Campus HR presses Apply at menu 2.2 and the system
gives goals (v19, decision 0022 B1; api/campus.py). Rules live in services/goal."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.goal_models import (
    GoalDetail,
    GoalHistoryRow,
    GoalList,
    ReassignIn,
    ReassignManyIn,
    ReassignOut,
    SubmitIn,
    ViewedIn,
    ViewedOut,
)
from app.core import actions
from app.core.auth import current_actor
from app.core.context import Actor
from app.core.errors import Forbidden, NotFound
from app.core.permissions import Granted, pick, require
from app.data.db import get_db
from app.data.goal_tables import GoalSheet
from app.services.goal import build, detail_view, goal_actions, list_view, reassign, submit

router = APIRouter(prefix='/api')


def _readers(actor: Actor = Depends(current_actor)) -> list[Granted]:
    found = goal_actions.readers(actor)
    if not found:
        raise Forbidden('PM-17', 'Bạn không có quyền xem goal sheet')
    return found


def _sheet(db: Session, found: list[Granted], gs_id: str) -> GoalSheet:
    """The goal sheet if it is in the reader's scope (BR-36.9: not a goal sheet of another Campus HR), else 403."""
    gs = db.get(GoalSheet, gs_id)
    if gs is None:
        raise NotFound(f'Không có goal sheet {gs_id}')
    actor = found[0].actor
    if pick(found, goal_actions.relations(db, actor, gs), own_appraisal=actor.emp_code == gs.emp_code) is None:
        raise Forbidden('PM-17', f'{gs_id} ngoài phạm vi dữ liệu của bạn (Campus HR không xem goal sheet của Campus HR, BR-36.9)')
    return gs


@router.get('/goal-sheets', response_model=GoalList)
def list_sheets(cycle: str | None = None, found: list[Granted] = Depends(_readers), db: Session = Depends(get_db)):
    return list_view.list_sheets(db, found[0].actor, found, cycle)


@router.post('/goal-sheets/reassign', response_model=list[ReassignOut])
def reassign_many(data: ReassignManyIn, found: list[Granted] = Depends(require('PM-16', 'X')), db: Session = Depends(get_db)):
    """Giao lại template for the selected rows "trùng template" (decision 0022 B3)."""
    actor = found[0].actor
    readers = found + goal_actions.readers(actor)
    sheets = [(_sheet(db, readers, x.goal_sheet_id), x.revision) for x in data.sheets]
    return reassign.reassign_many(db, actor, sheets, data.template_code, data.check)


@router.get('/goal-sheets/{gs_id}', response_model=GoalDetail)
def get_sheet(gs_id: str, found: list[Granted] = Depends(_readers), db: Session = Depends(get_db)):
    return detail_view.detail(db, found[0].actor, _sheet(db, found, gs_id))


@router.get('/goal-sheets/{gs_id}/history', response_model=list[GoalHistoryRow])
def get_history(gs_id: str, found: list[Granted] = Depends(_readers), db: Session = Depends(get_db)):
    return detail_view.history(db, _sheet(db, found, gs_id))


@router.post('/goal-sheets/{gs_id}/rubric-viewed', response_model=ViewedOut)
def rubric_viewed(gs_id: str, data: ViewedIn, found: list[Granted] = Depends(_readers), db: Session = Depends(get_db)):
    actor = found[0].actor
    gs = _sheet(db, found, gs_id)
    counted = submit.mark_viewed(db, actor, gs, data.kpi_code)
    rel = goal_actions.relations(db, actor, gs)
    blocked = actions.blocked_reasons(db, actor, [goal_actions.SUBMIT], gs, rel).get('submit')
    total = len(build.lines(db, gs))
    return {'counted': counted, 'viewed_count': total - len(goal_actions.unviewed(db, gs)),
            'can_submit': 'submit' in actions.allowed_actions(db, actor, [goal_actions.SUBMIT], gs, rel), 'blocked': blocked}


@router.post('/goal-sheets/{gs_id}/submit', response_model=GoalDetail)
def submit_goals(gs_id: str, data: SubmitIn, found: list[Granted] = Depends(require('PM-17', 'X')), db: Session = Depends(get_db)):
    actor = found[0].actor
    gs = _sheet(db, found, gs_id)
    submit.submit(db, actor, gs, data.revision)
    return detail_view.detail(db, actor, gs)


@router.post('/goal-sheets/{gs_id}/reassign', response_model=ReassignOut)
def reassign_goals(gs_id: str, data: ReassignIn, found: list[Granted] = Depends(require('PM-16', 'X')), db: Session = Depends(get_db)):
    actor = found[0].actor
    gs = _sheet(db, found + goal_actions.readers(actor), gs_id)
    return reassign.reassign(db, actor, gs, data.template_code, data.revision, data.check)
