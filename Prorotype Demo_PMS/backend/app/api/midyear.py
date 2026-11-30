"""Mid-Year of a goal sheet (INC-6, brief INC-06): the block of menu 5 / 6 / 3, the self rating (PM-18) and the L1 rating
(PM-28, backup PM-27) with Lưu nháp / Submit, the number being typed (suggest), comments (PM-20) with replies, files and
reactions, the Tổng kết tab (PM-18 / PM-28) and files of a KPI (PM-42 - PM-44).
Reading needs the same right as opening the goal sheet (PM-17, scope + BR-36.9); what is shown is filtered by
core/visibility.py from the role of that read grant. Rules live in services/midyear."""
from urllib.parse import quote

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.midyear_models import FileIn, MidYear, RatingIn, ReactionIn, SuggestIn, Suggestion, SummaryIn
from app.core import visibility
from app.core.auth import current_actor
from app.core.context import Actor
from app.core.errors import Forbidden, NotFound, RuleError
from app.core.permissions import Granted, pick
from app.data.db import get_db
from app.data.goal_tables import GoalSheet
from app.services.goal import goal_actions
from app.services.midyear import attachments, comment_files, comments, rating, reactions, summary, view
from app.services.midyear.sides import BY_NAME

router = APIRouter(prefix='/api')
PATH_SIDE = {'self': 'Employee', 'l1': 'L1'}


def _read(db: Session, actor: Actor, gs_id: str) -> tuple[GoalSheet, Granted]:
    """The goal sheet and the read grant that applies to it (its role = the viewer kind of core/visibility.py)."""
    gs = db.get(GoalSheet, gs_id)
    if gs is None:
        raise NotFound(f'Không có goal sheet {gs_id}')
    found = goal_actions.readers(actor)
    g = pick(found, goal_actions.relations(db, actor, gs), own_appraisal=actor.emp_code == gs.emp_code)
    if g is None:
        raise Forbidden('PM-17', f'{gs_id} ngoài phạm vi dữ liệu của bạn (Campus HR không xem goal sheet của Campus HR, BR-36.9)')
    return gs, g


def _block(db: Session, actor: Actor, gs_id: str) -> dict:
    gs, g = _read(db, actor, gs_id)
    return view.block(db, actor, gs, g.role)


def _side(path_side: str):
    if path_side not in PATH_SIDE:
        raise NotFound('Bên đánh giá là self hoặc l1')
    return BY_NAME[PATH_SIDE[path_side]]


@router.get('/goal-sheets/{gs_id}/mid-year', response_model=MidYear)
def get_mid_year(gs_id: str, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    return _block(db, actor, gs_id)


@router.post('/goal-sheets/{gs_id}/mid-year/suggest', response_model=Suggestion)
def suggest(gs_id: str, data: SuggestIn, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    gs, _ = _read(db, actor, gs_id)
    side = BY_NAME.get(data.side)
    if side is None:
        raise RuleError('VALIDATION', 'Bên đánh giá là Employee hoặc L1')
    return rating.suggest(db, actor, gs, side, data.kpi_code, data.achievement)


@router.put('/goal-sheets/{gs_id}/mid-year/{side}', response_model=MidYear)
def save(gs_id: str, side: str, data: RatingIn, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    gs, _ = _read(db, actor, gs_id)
    rating.save(db, actor, gs, _side(side), data.revision, [x.model_dump() for x in data.lines])
    return _block(db, actor, gs_id)


@router.post('/goal-sheets/{gs_id}/mid-year/{side}/submit', response_model=MidYear)
def submit(gs_id: str, side: str, data: RatingIn, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    gs, _ = _read(db, actor, gs_id)
    rating.submit(db, actor, gs, _side(side), data.revision, [x.model_dump() for x in data.lines])
    return _block(db, actor, gs_id)


@router.put('/goal-sheets/{gs_id}/mid-year/{side}/summary', response_model=MidYear)
def save_summary(gs_id: str, side: str, data: SummaryIn, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    gs, _ = _read(db, actor, gs_id)
    summary.save(db, actor, gs, _side(side), data.revision, data.model_dump(exclude={'revision'}))
    return _block(db, actor, gs_id)


@router.post('/goal-sheets/{gs_id}/comments', response_model=MidYear)
def add_comment(gs_id: str, text: str = Form(''), kpi_code: str | None = Form(None), parent_id: int | None = Form(None),
                files: list[UploadFile] = File(default_factory=list), actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    """A comment or a reply as a form (BR-16.5, BR-16.7): words and / or files, saved together or not at all. Only the first
    MAX_FILES + 1 files are read, each up to MAX_BYTES + 1 bytes: enough to say which file is too many or too big."""
    gs, _ = _read(db, actor, gs_id)
    sent = [comment_files.Upload(f.filename or '', f.file.read(attachments.MAX_BYTES + 1)) for f in files[:attachments.MAX_FILES + 1]]
    comments.add(db, actor, gs, kpi_code, text, parent_id, sent)
    return _block(db, actor, gs_id)


@router.get('/comment-attachments/{aid}')
def download_comment_file(aid: int, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    """A file of a comment: whoever sees the comment gets it, anyone else is told there is no such file (BR-16.7)."""
    row = comment_files.get(db, aid)
    gs_id = comments.get(db, row.feedback_id).goal_sheet_id
    try:
        gs, g = _read(db, actor, gs_id)
    except Forbidden:
        raise NotFound(f'Không có file {aid}') from None
    if not visibility.can_see(g.role, visibility.MY_COMMENTS, gs):
        raise NotFound(f'Không có file {aid}')
    shown = 'inline' if comment_files.is_image(row) else 'attachment'
    return Response(content=row.content, media_type=row.mime_type,
                    headers={'Content-Disposition': f"{shown}; filename*=UTF-8''{quote(row.file_name)}", 'X-Content-Type-Options': 'nosniff'})


@router.put('/comments/{feedback_id}/reaction', response_model=MidYear)
def react(feedback_id: int, data: ReactionIn, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    comment = comments.get(db, feedback_id)
    gs, _ = _read(db, actor, comment.goal_sheet_id)
    reactions.put(db, actor, gs, comment, data.reaction)
    return _block(db, actor, gs.goal_sheet_id)


@router.post('/goal-sheets/{gs_id}/attachments', response_model=MidYear)
def upload(gs_id: str, data: FileIn, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    gs, _ = _read(db, actor, gs_id)
    attachments.upload(db, actor, gs, data.kpi_code, data.side, data.file_name, data.content_base64)
    return _block(db, actor, gs_id)


@router.get('/attachments/{aid}')
def download(aid: int, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    row = attachments.get(db, aid)
    gs, g = _read(db, actor, row.goal_sheet_id)
    attachments.ensure_readable(g.role, gs, row)
    return Response(content=row.content, media_type='application/octet-stream',
                    headers={'Content-Disposition': f"attachment; filename*=UTF-8''{quote(row.file_name)}"})


@router.delete('/attachments/{aid}', response_model=MidYear)
def remove(aid: int, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    row = attachments.get(db, aid)
    gs, _ = _read(db, actor, row.goal_sheet_id)
    attachments.remove(db, actor, gs, row)
    return _block(db, actor, gs.goal_sheet_id)
