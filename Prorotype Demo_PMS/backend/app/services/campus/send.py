"""Send for Approval (statuses.yaml send_for_approval; BR-02.3, BR-40.5, BR-39.6, BR-41.2) from the two drawers of the
Campus HR: "Đề xuất thay đổi" (a proposal) and "Version mới" (Theo / Giữ each changed item, BR-40.3).

check=True runs everything and saves nothing: the confirm box shows the lines and whether approval is needed
(BR-39.5 asks the system to say what will happen before the Campus HR confirms). A version answer with no Giữ is
an Apply (BR-40.4, no approval): see apply.py.

Lines (New / Old, brief INC-04): one per item where the proposal differs from the bản gốc, Old = bản gốc, New = campus;
note = "Giữ giá trị đang dùng" (kept at a new version), "Đã duyệt trước" (campus part in force, unchanged) or
"Mới đề xuất"."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, clock, codes, rich_text, state_machine
from app.core.context import Actor
from app.core.errors import RuleError
from app.data.campus_tables import CampusRequest
from app.data.template_tables import CampusTemplate
from app.services.access.hr_people import corporate_hr_for_campus
from app.services.campus import campus_actions, items, proposal, state
from app.services.notify.send import notify

CAMPUS = 'Campus Template'
REQUEST = 'Campus Request'                  # its own status (v18, BR-41.1)
NOTE_MAX = 1000


def lines(db: Session, ct: CampusTemplate, content: dict) -> list[dict]:
    base, cur = state.latest(db, ct.template_code), state.current(db, ct)
    changed, part = set(state.changed_keys(db, ct)), set(state.part_keys(ct))
    out = []
    for k in items.campus_part(items.diff(base, content)):
        same_as_now = cur is not None and items.same_item(cur, content, k)
        note = ('Giữ giá trị đang dùng' if k in changed and same_as_now else
                'Đã duyệt trước' if k in part and same_as_now else 'Mới đề xuất')
        out.append({'key': k, 'item': items.label(content, base, k), 'old': items.value(base, content, k, new=False),
                    'new': items.value(content, base, k), 'note': note, 'reject_reason': None})
    return out


def _nothing_to_approve(db: Session, ct: CampusTemplate, content: dict) -> None:
    v = state.latest_version(db, ct.template_code)
    if not items.campus_part(items.diff(state.latest(db, ct.template_code), content)):
        raise RuleError('BR-40.6', f'Đề xuất trùng nguyên bản gốc v{v}: dùng Apply nguyên bản gốc, không cần duyệt')
    if not items.campus_part(items.diff(state.follow_all(db, ct), content)):
        what = ('giống bản campus nhận được khi Theo hết version mới (Apply, không cần duyệt)' if state.changed_keys(db, ct)
                else f'chưa đổi gì so với bản đang dùng của {ct.org_code}')
        raise RuleError('BR-40.4', f'Không có gì cần duyệt: đề xuất {what}')


def clean_note(note: str | None) -> str | None:
    if (msg := rich_text.error(note, NOTE_MAX, 'Ghi chú')):
        raise RuleError('CR-015', msg, {'note': msg})
    return rich_text.clean(note)


def _start(db: Session, actor: Actor, ct: CampusTemplate, rev: int | None, action) -> None:
    state.check_revision(ct, rev)
    actions.ensure(db, actor, action, ct, campus_actions.relations(db, actor, ct.org_code))


def create(db: Session, actor: Actor, ct: CampusTemplate, content: dict, note: str | None) -> CampusRequest:
    """REQ-<n> (DR-44) in the cycle of the campus row, campus → Waiting Approval; the bản đang dùng stays in force until the
    approved version is Applied (BR-40.3, decision 0022 B2). The Corporate HR in charge of the campus are told (BR-41.7)."""
    taken = list(db.scalars(select(CampusRequest.req_code)))
    before, shown = ct.status, lines(db, ct, content)          # lines first: "Giữ" is read while the campus is still New
    state_machine.transition(db, CAMPUS, ct, f'{ct.template_code}/{ct.org_code}', 'send_for_approval', actor, 'CAHR')
    ct.status_before_request = before
    r = CampusRequest(req_code=codes.sequence('REQ', taken, 3), template_code=ct.template_code, org_code=ct.org_code,
                      cycle_id=ct.cycle_id,
                      base_version=state.latest_version(db, ct.template_code), change_lines=shown,
                      proposal=content, note=note, requested_by=actor.emp_code, requested_at=clock.now(db), status_before=before)
    state_machine.transition(db, REQUEST, r, r.req_code, 'send_for_approval', actor, 'CAHR')
    db.add(r)
    state.bump(ct)
    notify(db, 'REQUEST_SUBMITTED', corporate_hr_for_campus(db, ct.org_code),          # BR-41.7, recipients as DR-43
           {'mã yêu cầu': r.req_code, 'template': ct.template_code, 'campus': ct.org_code}, link=f'/library/requests/{r.req_code}')
    db.flush()
    return r


def proposal_outcome(db: Session, actor: Actor, ct: CampusTemplate, form: dict, check: bool) -> dict:
    _start(db, actor, ct, form.get('revision'), campus_actions.PROPOSE)
    content = proposal.build(db, ct, form)
    _nothing_to_approve(db, ct, content)
    note = clean_note(form.get('note'))
    if check:
        return {'needs_approval': True, 'status_after': 'Waiting Approval', 'lines': lines(db, ct, content), 'req_code': None}
    r = create(db, actor, ct, content, note)
    return {'needs_approval': True, 'status_after': ct.status, 'lines': r.change_lines, 'req_code': r.req_code}


def kept(db: Session, ct: CampusTemplate, keep: list[str]) -> dict:
    """Follow the new version except the items kept at the value in force (BR-40.3); attributes only follow."""
    changed, cur = state.changed_keys(db, ct), state.current(db, ct)
    wrong = [k for k in keep if k not in changed]
    attrs = [k for k in keep if k.startswith('attr:')]
    if wrong or attrs:
        msg = ('Thuộc tính KPI chỉ có Theo: campus không giữ riêng target, cách đo, Auto Rating (BR-40.3, BR-10.2)' if attrs
               else f'Không phải item thay đổi của version mới: {", ".join(wrong)}')
        raise RuleError('BR-40.3', msg, {'keep': msg})
    content = state.follow_all(db, ct)
    for k in sorted(keep, key=lambda x: items.ORDER[x.split(':')[0]]):
        items.take(content, cur, k)
    return content
