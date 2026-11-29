"""Menu 2.2, bản campus (INC-4): Campus HR proposes, sends, withdraws, applies for his campus (PM-11); Corporate HR
approves or rejects (PM-12) from the tab "Yêu cầu sửa đổi" (v18). Rules live in services/campus."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.campus_models import (
    ApplyIn,
    ApplyOut,
    ApproveIn,
    Outcome,
    ProposalIn,
    RejectIn,
    RequestDetail,
    RequestGroups,
    ResetIn,
    ResetLevel,
    VersionIn,
    WithdrawIn,
)
from app.core.auth import current_actor
from app.core.context import Actor
from app.core.errors import Forbidden, NotFound
from app.core.permissions import Granted, grants, require
from app.data.campus_tables import CampusRequest
from app.data.db import get_db
from app.services.campus import apply, proposal, request_groups, request_view, review, send, state, views
from app.services.template.templates import sees_all

router = APIRouter(prefix='/api')


def _reader(actor: Actor = Depends(current_actor)) -> list[Granted]:
    """Who may read requests: PM-12 (Corporate HR A, Campus HR R on his campus); a Corporate HR who approves reads them."""
    found = grants(actor, 'PM-12', 'R') + grants(actor, 'PM-12', 'A')
    if not found:
        raise Forbidden('PM-12', 'Bạn không có quyền xem yêu cầu của campus')
    return found


def _campus(db: Session, found: list[Granted], code: str, org: str):
    actor = found[0].actor
    if not views.visible(db, actor, sees_all(found), org):
        raise Forbidden('PM-11', f'Campus HR chỉ xem và đề xuất bản campus của campus mình (BR-10.1): {org} không phải campus của bạn')
    return state.row(db, code, org)


def _request(db: Session, found: list[Granted], req: str) -> CampusRequest:
    r = db.get(CampusRequest, req)
    if r is None:
        raise NotFound(f'Không có yêu cầu {req}')
    if not views.visible(db, found[0].actor, sees_all(found), r.org_code):
        raise Forbidden('PM-12', f'{req} là yêu cầu của campus khác (BR-10.1)')
    return r


@router.post('/templates/{code}/campus/{org}/apply', response_model=ApplyOut)
def apply_campus(code: str, org: str, data: ApplyIn, found: list[Granted] = Depends(require('PM-13', 'X')), db: Session = Depends(get_db)):
    """Apply = Apply Template Library to Employee (SP2 → SP3): the system then gives goals (decision 0022 B1)."""
    return apply.apply(db, found[0].actor, _campus(db, found, code, org), data.mode, data.revision, data.check)


@router.post('/templates/{code}/campus/{org}/rubric-reset', response_model=list[ResetLevel])
def rubric_reset(code: str, org: str, data: ResetIn, found: list[Granted] = Depends(require('PM-11', 'C')), db: Session = Depends(get_db)):
    """Reset To Default of a rubric the Campus HR is writing in a proposal (BR-07.2): the levels after the reset, not saved."""
    return proposal.reset_levels(db, _campus(db, found, code, org), data.kpi_code, data.part, [lv.model_dump() for lv in data.levels])


@router.post('/templates/{code}/campus/{org}/proposal', response_model=Outcome)
def propose(code: str, org: str, data: ProposalIn, found: list[Granted] = Depends(require('PM-11', 'C')), db: Session = Depends(get_db)):
    form = data.model_dump()
    form['rubrics'] = {k: [lv.model_dump() for lv in v] for k, v in data.rubrics.items()}
    return send.proposal_outcome(db, found[0].actor, _campus(db, found, code, org), form, data.check)


@router.post('/templates/{code}/campus/{org}/version', response_model=Outcome)
def new_version(code: str, org: str, data: VersionIn, found: list[Granted] = Depends(require('PM-11', 'C')), db: Session = Depends(get_db)):
    return apply.version(db, found[0].actor, _campus(db, found, code, org), data.keep, data.note, data.revision, data.check)


@router.get('/campus-requests', response_model=RequestGroups)
def list_requests(cycle: str | None = None, found: list[Granted] = Depends(_reader), db: Session = Depends(get_db)):
    """Tab Yêu cầu sửa đổi: one group per template, its requests under it; number = templates waiting (DR-50); only the
    requests of the chosen cycle when `cycle` is given (decision 0022 B3)."""
    return request_groups.groups(db, found[0].actor, sees_all(found), cycle)


@router.get('/campus-requests/{req}', response_model=RequestDetail)
def get_request(req: str, found: list[Granted] = Depends(_reader), db: Session = Depends(get_db)):
    return request_view.request_detail(db, found[0].actor, _request(db, found, req), sees_all(found))


def _after(db: Session, found: list[Granted], r: CampusRequest) -> dict:
    return request_view.request_detail(db, found[0].actor, r, sees_all(found))


@router.post('/campus-requests/{req}/approve', response_model=RequestDetail)
def approve(req: str, data: ApproveIn, found: list[Granted] = Depends(require('PM-12', 'A')), db: Session = Depends(get_db)):
    r = _request(db, found, req)
    review.approve(db, found[0].actor, r, data.comment)
    return _after(db, found, r)


@router.post('/campus-requests/{req}/reject', response_model=RequestDetail)
def reject(req: str, data: RejectIn, found: list[Granted] = Depends(require('PM-12', 'A')), db: Session = Depends(get_db)):
    r = _request(db, found, req)
    review.reject(db, found[0].actor, r, data.reason, data.line_reasons)
    return _after(db, found, r)


@router.post('/campus-requests/{req}/withdraw', response_model=RequestDetail)
def withdraw(req: str, data: WithdrawIn, found: list[Granted] = Depends(require('PM-11', 'U')), db: Session = Depends(get_db)):
    r = _request(db, found, req)
    review.withdraw(db, found[0].actor, r, data.reason)
    return _after(db, found, r)
