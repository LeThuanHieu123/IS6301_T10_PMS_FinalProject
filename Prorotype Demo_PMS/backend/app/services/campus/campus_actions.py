"""Buttons of the bản campus (menu 2.2) and of a campus request, one Action each (core/actions.py), guarded by the rule
that can block it now. Rights: PM-11 (Campus HR C R U on his campus: propose, send, Withdraw; Corporate HR R), PM-13
(Campus HR X: Apply = Apply Template Library to Employee, the system then gives goals, v19 decision 0022 B1; the first
Apply of a cycle is allowed past the lock date until the Mid-Year close, decision 0023 B1), PM-12
(Corporate HR A: approve / reject; Campus HR R on his campus). Only the cycle the campus works on changes (cycle_of)."""
from sqlalchemy.orm import Session

from app.core import clock
from app.core.actions import Action
from app.core.context import Actor
from app.core.permissions import Granted
from app.core.scope import org_subtree
from app.data.campus_tables import CampusRequest
from app.data.config_tables import AppraisalCycle
from app.data.template_tables import CampusTemplate, Template
from app.services.campus import cycle_of, lock, state
from app.services.org.people import display_name

OPEN = ('New', 'Applied', 'Approved', 'Rejected')     # statuses a campus may send from (statuses.yaml send_for_approval)


def relations(db: Session, actor: Actor, org: str) -> set[str]:
    """The bản campus of a campus in the actor's own unit is 'campus' to him (PM-11 / PM-12 scope campus, BR-10.1)."""
    return {'campus'} if actor.org_code and org in org_subtree(db, actor.org_code) else set()


def _template_open(db: Session, ct: CampusTemplate):
    if db.get(Template, ct.template_code).status != 'Published':
        return 'BR-38.4', 'Template đang Revoked: campus không sửa, không gửi duyệt, không Apply (BR-38.4)'
    return None


def _locked(db: Session, cycle_id: int):
    c = lock.locked_cycle(db, cycle_id, clock.today(db))
    return ('BR-39.6', lock.reason(c)) if c else None


def _cycle_open(db: Session, ct: CampusTemplate):
    """Only the newest running cycle of the campus changes; an older one is only looked at (decision 0022 B2)."""
    if cycle_of.is_working(db, ct):
        return None
    c = db.get(AppraisalCycle, ct.cycle_id)
    return 'TR', f'{c.cycle_code} ({c.org_code}) chỉ xem: chỉ làm trên chu kỳ đang chạy mới nhất của campus'


def _open(db: Session, ct: CampusTemplate):
    return _cycle_open(db, ct) or _template_open(db, ct) or _locked(db, ct.cycle_id)


def _first_apply_lock(db: Session, ct: CampusTemplate):
    """BR-39.11 (decision 0023 B1): from the lock date the bản đang dùng no longer changes (BR-39.6), except the first Apply of
    the template at the campus in the cycle (no bản đang dùng yet): it changes no goal sheet given before, so it stays allowed
    until the Mid-Year close. Example: C03 forgot TPL-NAS; on 10/05 it can still Apply, its 2 people get goals (hạn 17/05)."""
    c = lock.locked_cycle(db, ct.cycle_id, clock.today(db))
    if c is None:
        return None
    if ct.current_snapshot_id is None and clock.today(db) <= c.my_close_date:
        return None
    if ct.current_snapshot_id is None:
        return 'DR-24', (f'Đã qua ngày đóng Mid-Year {c.my_close_date:%d/%m/%Y} của {c.cycle_code} ({c.org_code}): lần Apply đầu chỉ '
                         'được tới hết ngày đó (BR-39.11, DR-24)')
    return 'BR-39.6', lock.reason(c)


def _apply_open(db: Session, ct: CampusTemplate):
    return _cycle_open(db, ct) or _template_open(db, ct) or _first_apply_lock(db, ct)


def _propose_guard(db: Session, actor: Actor, g: Granted, ct: CampusTemplate):
    if (closed := _template_open(db, ct)):
        return closed
    if ct.status == 'Waiting Approval':
        return 'BR-41.3', 'Đang có yêu cầu chờ duyệt: Withdraw yêu cầu đó trước rồi đề xuất lại'
    if ct.status not in OPEN:
        return 'TR', f'Bản campus đang {ct.status}: không đề xuất được'
    return _cycle_open(db, ct) or _locked(db, ct.cycle_id)


def _version_guard(db: Session, actor: Actor, g: Granted, ct: CampusTemplate):
    if not state.changed_keys(db, ct):
        return 'BR-40.3', 'Không có version mới nào khác bản đang dùng'
    return _open(db, ct)


def _apply_guard(db: Session, actor: Actor, g: Granted, ct: CampusTemplate):
    if ct.status != 'New':
        return 'TR', f'Bản campus đang {ct.status}: chỉ Apply khi có bản gốc mới hoặc chu kỳ mới (New)'
    return _apply_open(db, ct)


def _approved_guard(db: Session, actor: Actor, g: Granted, ct: CampusTemplate):
    if ct.status != 'Approved' or state.approved(db, ct) is None:
        return 'BR-39.2', f'Bản campus đang {ct.status}: chỉ Apply bản đã duyệt khi yêu cầu đã được duyệt (Approved)'
    return _apply_open(db, ct)


def _original_guard(db: Session, actor: Actor, g: Granted, ct: CampusTemplate):
    if ct.status not in ('New', 'Applied', 'Approved', 'Rejected'):
        return 'TR', f'Bản campus đang {ct.status}: không Apply nguyên bản gốc được'
    if ct.status in ('New', 'Applied') and not state.part_keys(ct):   # v19: Applied with a campus part = Approved of v18
        tail = 'không có gì để bỏ' if ct.status == 'Applied' else 'bấm Apply'
        return 'BR-40.6', f'Bản đang dùng không có phần riêng: {tail}'
    return _apply_open(db, ct)


def _withdraw_guard(db: Session, actor: Actor, g: Granted, ct: CampusTemplate):
    if ct.status != 'Waiting Approval':
        return 'BR-41.3', 'Không có yêu cầu nào đang chờ duyệt để Withdraw'
    return _cycle_open(db, ct)


PROPOSE = Action('propose', 'PM-11', 'C', _propose_guard)
VERSION = Action('version', 'PM-11', 'C', _version_guard)
APPLY = Action('apply', 'PM-13', 'X', _apply_guard)
APPLY_APPROVED = Action('apply_approved', 'PM-13', 'X', _approved_guard)
APPLY_ORIGINAL = Action('apply_original', 'PM-13', 'X', _original_guard)
WITHDRAW = Action('withdraw', 'PM-11', 'U', _withdraw_guard)
CAMPUS_ALL = [APPLY, APPLY_APPROVED, VERSION, PROPOSE, APPLY_ORIGINAL, WITHDRAW]


def _handled(db: Session, r: CampusRequest):
    if r.status == 'Waiting Approval':
        return None
    who ='Hệ thống' if r.reviewed_by in (None, 'SYS') else display_name(db, r.reviewed_by)
    if r.status == 'Withdrawn' and r.reviewed_by is None:
        who = display_name(db, r.requested_by)
    return 'DR-06', f'{r.req_code} đã được xử lý bởi {who} ({r.status}{f", {r.reviewed_at:%d/%m/%Y}" if r.reviewed_at else ""})'


def _approve_guard(db: Session, actor: Actor, g: Granted, r: CampusRequest):
    return _handled(db, r) or _locked(db, r.cycle_id)


def _reject_guard(db: Session, actor: Actor, g: Granted, r: CampusRequest):
    return _handled(db, r)


APPROVE = Action('approve', 'PM-12', 'A', _approve_guard)
REJECT = Action('reject', 'PM-12', 'A', _reject_guard)
WITHDRAW_REQUEST = Action('withdraw', 'PM-11', 'U', _reject_guard)
REQUEST_ALL = [APPROVE, REJECT, WITHDRAW_REQUEST]
