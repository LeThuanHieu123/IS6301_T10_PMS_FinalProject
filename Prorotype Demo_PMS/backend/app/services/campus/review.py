"""What happens to a request after it is sent (docx 5.2 C, F; statuses.yaml Campus Template):

- Corporate HR approves the whole request (BR-10.3, BR-11.2; no partial approval, no editing): campus → Approved and
  the Campus HR are told (REQUEST_APPROVED); the bản đang dùng does not change until the Campus HR presses Apply
  (apply.py mode approved; v19 decision 0022 B2, B5). Not from the lock date (BR-39.6).
- Corporate HR rejects with a reason, and may write a reason per line (BR-11.1): campus → Rejected and the Campus HR are
  told with the reason (REQUEST_REJECTED, BR-41.8); the campus fixes and sends again (TS-07.1: REQ-002 Rejected, REQ-003 Approved).
- Campus HR withdraws (BR-41.3): campus back to the status before sending.
- Corporate HR revokes the template (BR-41.4, v18): campus → Revoked, request → Withdrawn "Corporate HR đã revoke
  template", Campus HR told (REQUEST_WITHDRAWN_BY_REVOKE).
The request has its own status (statuses.yaml Campus Request, v18): Waiting Approval → Approved / Rejected / Withdrawn.
- Lock date reached (BR-39.7): the system rejects, reason filled in, Campus HR told (REQUEST_AUTO_REJECTED).
Two Corporate HR on one request: the first click wins, the second sees "đã được xử lý bởi …" (DR-06)."""
from sqlalchemy.orm import Session

from app.core import actions, clock, state_machine
from app.core.context import SYSTEM, Actor
from app.core.errors import RuleError
from app.data.campus_tables import CampusRequest
from app.data.config_tables import AppraisalCycle
from app.data.stamp_columns import SYS
from app.services.access.hr_people import campus_hr
from app.services.campus import campus_actions, send, state
from app.services.notify.send import notify

REVOKED_REASON = 'Corporate HR đã revoke template'


def _key(r: CampusRequest) -> str:
    return f'{r.template_code}/{r.org_code}'


def _close(db: Session, r: CampusRequest, event: str, actor: Actor, role: str, by: str | None, comment: str | None) -> None:
    state_machine.transition(db, send.REQUEST, r, r.req_code, event, actor, role, reason=comment)
    r.reviewed_by, r.reviewed_at, r.review_comment = by, clock.now(db), comment


def _row(db: Session, r: CampusRequest):
    """The template at the campus in the cycle of the request (v19: one row per cycle)."""
    return state.row_in(db, r.template_code, r.org_code, r.cycle_id)


def _start(db: Session, actor: Actor, r: CampusRequest, action) -> None:
    actions.ensure(db, actor, action, r, campus_actions.relations(db, actor, r.org_code))


def approve(db: Session, actor: Actor, r: CampusRequest, comment: str | None) -> None:
    _start(db, actor, r, campus_actions.APPROVE)
    ct = _row(db, r)
    state_machine.transition(db, send.CAMPUS, ct, _key(r), 'approve_request', actor, 'CHR', reason=r.req_code)
    ct.status_before_request = None
    _close(db, r, 'approve_request', actor, 'CHR', actor.emp_code, (comment or '').strip()[:500] or None)
    state.bump(ct)
    notify(db, 'REQUEST_APPROVED', campus_hr(db, r.org_code), {'mã yêu cầu': r.req_code, 'template': r.template_code},
           link=f'/library/templates/{r.template_code}')
    db.flush()


def reject(db: Session, actor: Actor, r: CampusRequest, reason: str | None, line_reasons: dict[str, str]) -> None:
    _start(db, actor, r, campus_actions.REJECT)
    why = (reason or '').strip()
    if not why:
        raise RuleError('BR-11.1', 'Từ chối bắt buộc ghi lý do (BR-11.1)', {'reason': 'Ghi lý do từ chối (BR-11.1)'})
    if len(why) > 500:
        raise RuleError('BR-11.1', 'Lý do tối đa 500 ký tự', {'reason': 'Lý do tối đa 500 ký tự'})
    keys = {x['key'] for x in r.change_lines}
    if (bad := [k for k in line_reasons if k not in keys]):
        raise RuleError('BR-11.1', f'Không có dòng thay đổi {", ".join(bad)} trong {r.req_code}')
    ct = _row(db, r)
    state_machine.transition(db, send.CAMPUS, ct, _key(r), 'reject_request', actor, 'CHR', reason=why)
    r.change_lines = [{**x, 'reject_reason': (line_reasons.get(x['key']) or '').strip()[:500] or None} for x in r.change_lines]
    ct.status_before_request = None
    _close(db, r, 'reject_request', actor, 'CHR', actor.emp_code, why)
    state.bump(ct)
    notify(db, 'REQUEST_REJECTED', campus_hr(db, r.org_code), {'mã yêu cầu': r.req_code, 'template': r.template_code, 'lý do': why},
           link=f'/library/requests/{r.req_code}')                                         # BR-41.8
    db.flush()


def withdraw(db: Session, actor: Actor, r: CampusRequest, reason: str | None) -> None:
    """Campus HR takes the request back (BR-41.3); nobody reviewed it, so reviewed_by stays empty
    (Local_Config_CR, the request of C05: REQ-004 here, DR-44)."""
    _start(db, actor, r, campus_actions.WITHDRAW_REQUEST)
    ct = _row(db, r)
    state_machine.transition(db, send.CAMPUS, ct, _key(r), 'withdraw_request', actor, 'CAHR', resolved=r.status_before)
    ct.status_before_request = None
    why = (reason or '').strip()[:500]
    _close(db, r, 'withdraw_request', actor, 'CAHR', None, f'Campus HR tự rút ngày {clock.today(db):%d/%m/%Y}' + (f' {why}' if why else '')
           + f'; status quay về {r.status_before}')
    state.bump(ct)
    db.flush()


def withdrawn_by_revoke(db: Session, ct) -> None:
    """Called by Revoke (publish.revoke) right after the campus went Waiting Approval → Revoked (BR-41.4, v18)."""
    r = state.pending(db, ct)
    if r is None:
        return
    _close(db, r, 'revoke_template', SYSTEM, 'SYS', SYS, REVOKED_REASON)
    ct.status_before_request = None
    notify(db, 'REQUEST_WITHDRAWN_BY_REVOKE', campus_hr(db, ct.org_code), {'mã yêu cầu': r.req_code, 'template': r.template_code},
           link=f'/library/requests/{r.req_code}')


def auto_reject(db: Session, r: CampusRequest, cycle: AppraisalCycle) -> None:
    """Lock date reached (BR-39.7). Reason as Local_Config_CR, the request of C03 (REQ-005 here, DR-44)."""
    ct = _row(db, r)
    day = clock.today(db)
    why = (f'Tự từ chối ngày {day:%d/%m/%Y}: đã tới ngày khóa điều chỉnh mục tiêu của {cycle.cycle_code} ({cycle.org_code}); '
           'gửi lại được khi chu kỳ Closed')
    state_machine.transition(db, send.CAMPUS, ct, _key(r), 'lock_date_reached', SYSTEM, 'SYS', reason=why)
    ct.status_before_request = None
    _close(db, r, 'lock_date_reached', SYSTEM, 'SYS', SYS, why)
    state.bump(ct)
    notify(db, 'REQUEST_AUTO_REJECTED', campus_hr(db, r.org_code),
           {'mã yêu cầu': r.req_code, 'template': r.template_code, 'ngày khóa': f'{cycle.goal_lock_date:%d/%m/%Y}'},
           link=f'/library/requests/{r.req_code}')
