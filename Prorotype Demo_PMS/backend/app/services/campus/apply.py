"""Apply at menu 2.2 = "Apply Template Library to Employee" (SP2; statuses.yaml apply_campus_version; v19 decision 0022
B1, B2). The chosen version becomes the bản đang dùng of the campus in the cycle (always Applied) and the system gives
goals across the campus (services/goal/assign.on_apply) and re-applies the goal sheets of the template (BR-39.4).

- follow (status New): the last bản gốc version plus the campus part a new version did not touch (BR-40.4); in a new
  cycle with no newer bản gốc this is exactly the version carried from the cycle before (BR-40.7, no approval).
  Example TS-40.1: C02 activates CYC-2027, TPL-TCH carries v1 + rubric COM-01, Apply -> Applied, teachers get goals.
- approved (status Approved): the version Corporate HR approved (the request proposal). Example: REQ-001 approved on
  10/01/2026, C02 presses Apply on 14/01 -> Applied with rubric COM-01 riêng, teachers of C02 get goals.
- original (New / Approved / Rejected): the last version without any campus part (BR-40.6); the old part stops, its
  history stays (DR-07).
- Version mới with Theo / Giữ: no Giữ = follow; any Giữ = Send for Approval (BR-40.5, send.py)."""
import copy

from sqlalchemy.orm import Session

from app.core import actions, state_machine
from app.core.context import Actor
from app.core.errors import RuleError
from app.data.template_tables import CampusTemplate
from app.services.campus import campus_actions, current, items, send, state
from app.services.org.people import display_name
from app.services.template import weights

MODES = ('follow', 'original', 'approved')
ACTION = {'follow': campus_actions.APPLY, 'original': campus_actions.APPLY_ORIGINAL, 'approved': campus_actions.APPLY_APPROVED}


def _weights_ok(content: dict) -> None:
    problems = weights.weight_problems(content)
    if problems:
        msg = ('Theo hết version mới làm tổng trọng số chưa đúng 100% (' + '; '.join(problems) + '): dùng Đề xuất thay đổi '
               'để sửa trọng số rồi gửi duyệt (BR-02.3)')
        raise RuleError('BR-02.3', msg, {'kras': msg})


def _version_of(db: Session, ct: CampusTemplate, mode: str) -> tuple[dict, int, str]:
    """(content, bản gốc version it builds on, reason for the History) of the mode."""
    v = state.latest_version(db, ct.template_code)
    if mode == 'original':
        return state.latest(db, ct.template_code), v, f'Apply nguyên bản gốc v{v}'
    if mode == 'approved':
        r = state.approved(db, ct)
        return copy.deepcopy(r.proposal), r.base_version, f'Apply bản đã duyệt {r.req_code}'
    carried = ct.current_snapshot_id is None and ct.carried_snapshot_id is not None and ct.base_version == v
    reason = f'Apply bản mang sang từ chu kỳ trước (v{v})' if carried else f'Theo hết bản gốc v{v}'
    return state.follow_all(db, ct), v, reason


def _do(db: Session, actor: Actor, ct: CampusTemplate, content: dict, base_version: int, reason: str, approved: bool) -> str:
    from app.services.goal import assign  # goal sheets build on the bản campus, not the other way round
    state_machine.transition(db, send.CAMPUS, ct, f'{ct.template_code}/{ct.org_code}', 'apply_campus_version', actor, 'CAHR',
                             to='Applied', reason=reason)
    current.set_current(db, actor, ct, content, base_version, reason, approved_by_chr=approved)
    state.bump(ct)
    assign.on_apply(db, ct, display_name(db, actor.emp_code))
    db.flush()
    return 'Applied'


def preview(db: Session, ct: CampusTemplate, content: dict) -> dict:
    """Confirm box of an Apply (BR-39.5, decision 0022 B1): goal sheets given, trùng / chưa có template, Submit lại."""
    from app.services.goal import assign, reapply
    return {'resubmit': reapply.preview(db, ct, content), 'assign': assign.preview(db, ct)}


def apply(db: Session, actor: Actor, ct: CampusTemplate, mode: str, rev: int | None, check: bool = False) -> dict:
    """check=True says what the Apply would do without saving, for the confirm box (BR-39.5)."""
    if mode not in MODES:
        raise RuleError('BR-40.4', 'Cách Apply là follow (theo hết / bản mang sang), approved (bản đã duyệt) hoặc original '
                                   '(nguyên bản gốc)')
    state.check_revision(ct, rev)
    actions.ensure(db, actor, ACTION[mode], ct, campus_actions.relations(db, actor, ct.org_code))
    content, base, reason = _version_of(db, ct, mode)
    if mode == 'follow':
        _weights_ok(content)
    part = len(items.campus_part(items.diff(state.version(db, ct.template_code, base), content)))
    if check:
        return {'status_after': 'Applied', 'part': part, **preview(db, ct, content)}
    return {'status_after': _do(db, actor, ct, content, base, reason, mode == 'approved'), 'part': len(ct.override_lines or [])}


def version(db: Session, actor: Actor, ct: CampusTemplate, keep: list[str], note: str | None, rev: int | None, check: bool) -> dict:
    """Answer of the drawer "Version mới": no Giữ → Apply now; Giữ → a request (the bản đang dùng stays meanwhile)."""
    state.check_revision(ct, rev)
    actions.ensure(db, actor, campus_actions.VERSION, ct, campus_actions.relations(db, actor, ct.org_code))
    content = send.kept(db, ct, keep)
    _weights_ok(content)
    if not keep:
        shown = send.lines(db, ct, content)                 # the campus part that stays (Đã duyệt trước), before it moves
        if check:
            return {'needs_approval': False, 'status_after': 'Applied', 'lines': shown, 'req_code': None, **preview(db, ct, content)}
        actions.ensure(db, actor, campus_actions.APPLY, ct, campus_actions.relations(db, actor, ct.org_code))
        v = state.latest_version(db, ct.template_code)
        return {'needs_approval': False, 'status_after': _do(db, actor, ct, content, v, f'Theo hết bản gốc v{v}', False),
                'lines': shown, 'req_code': None}
    note = send.clean_note(note)
    if check:
        return {'needs_approval': True, 'status_after': 'Waiting Approval', 'lines': send.lines(db, ct, content), 'req_code': None}
    r = send.create(db, actor, ct, content, note)
    return {'needs_approval': True, 'status_after': ct.status, 'lines': r.change_lines, 'req_code': r.req_code}
