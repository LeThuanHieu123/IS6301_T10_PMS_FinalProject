"""Year-End of a goal sheet, employee side (INC-7a, brief INC-07 "INC-7a"): the block of menu 6 tab Year-End (read by
whoever may open the goal sheet, PM-17, filtered by core/visibility.py), the self rating (PM-18) with Lưu nháp / Submit, the
number being typed (suggest), the Tổng kết boxes, the files of the employee (PM-42; download is GET /attachments/<id>,
api/midyear.py) and the extension of menu 3 (PM-23). Rules live in services/yearend. The L1 side comes with INC-7b."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.midyear import _read
from app.api.midyear_models import FileIn, RatingIn, SuggestIn, Suggestion, SummaryIn
from app.api.yearend_models import ExtendIn, YearEnd
from app.core.auth import current_actor
from app.core.context import Actor
from app.core.errors import NotFound, RuleError
from app.data.db import get_db
from app.services.midyear import attachments, summary
from app.services.yearend import extend, rating, view
from app.services.yearend.sides import SELF

router = APIRouter(prefix='/api')


def _block(db: Session, actor: Actor, gs_id: str) -> dict:
    gs, g = _read(db, actor, gs_id)
    return view.block(db, actor, gs, g.role)


@router.get('/goal-sheets/{gs_id}/year-end', response_model=YearEnd)
def get_year_end(gs_id: str, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    return _block(db, actor, gs_id)


@router.post('/goal-sheets/{gs_id}/year-end/suggest', response_model=Suggestion)
def suggest(gs_id: str, data: SuggestIn, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    gs, _ = _read(db, actor, gs_id)
    if data.side != 'Employee':
        raise RuleError('VALIDATION', 'Year-End phía nhân viên: bên đánh giá là Employee')
    return rating.suggest(db, actor, gs, data.kpi_code, data.achievement)


@router.put('/goal-sheets/{gs_id}/year-end/self', response_model=YearEnd)
def save(gs_id: str, data: RatingIn, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    gs, _ = _read(db, actor, gs_id)
    rating.save(db, actor, gs, data.revision, [x.model_dump() for x in data.lines])
    return _block(db, actor, gs_id)


@router.post('/goal-sheets/{gs_id}/year-end/self/submit', response_model=YearEnd)
def submit(gs_id: str, data: RatingIn, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    gs, _ = _read(db, actor, gs_id)
    rating.submit(db, actor, gs, data.revision, [x.model_dump() for x in data.lines])
    return _block(db, actor, gs_id)


@router.put('/goal-sheets/{gs_id}/year-end/self/summary', response_model=YearEnd)
def save_summary(gs_id: str, data: SummaryIn, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    gs, _ = _read(db, actor, gs_id)
    summary.save(db, actor, gs, SELF, data.revision, data.model_dump(exclude={'revision'}))
    return _block(db, actor, gs_id)


@router.post('/goal-sheets/{gs_id}/year-end/attachments', response_model=YearEnd)
def upload(gs_id: str, data: FileIn, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    gs, _ = _read(db, actor, gs_id)
    attachments.upload(db, actor, gs, data.kpi_code, data.side, data.file_name, data.content_base64, phase=SELF.phase)
    return _block(db, actor, gs_id)


@router.delete('/year-end/attachments/{aid}', response_model=YearEnd)
def remove(aid: int, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    row = attachments.get(db, aid)
    if row.phase != SELF.phase:
        raise NotFound(f'Không có file Year-End {aid}')
    gs, _ = _read(db, actor, row.goal_sheet_id)
    attachments.remove(db, actor, gs, row)
    return _block(db, actor, gs.goal_sheet_id)


@router.post('/goal-sheets/{gs_id}/year-end/extend', response_model=YearEnd)
def extend_due(gs_id: str, data: ExtendIn, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    gs, _ = _read(db, actor, gs_id)
    extend.extend(db, actor, gs, data.revision, data.due_date, data.reason)
    return _block(db, actor, gs_id)
