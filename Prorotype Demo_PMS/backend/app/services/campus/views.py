"""The bản campus and the requests as the API shows them (menu 2.2): the `campus` block of a template detail for the
Campus HR, the rows of tab Campus, one row of a request (tab Yêu cầu sửa đổi: request_groups; its page: request_view).
Buttons come from campus_actions."""
from sqlalchemy.orm import Session

from app.core import actions, clock, stamps
from app.core.context import Actor
from app.data.campus_tables import CampusRequest
from app.data.config_tables import AppraisalCycle
from app.data.org_tables import OrgUnit
from app.data.template_tables import CampusTemplate, Template
from app.services.campus import campus_actions, cycle_of, items, lock, state
from app.services.org.people import display_name
from app.services.template import content as template_content
from app.services.template import diff


def _org_name(db: Session, org: str) -> str:
    o = db.get(OrgUnit, org)
    return o.org_name if o else org


def current_label(db: Session, ct: CampusTemplate) -> str | None:
    if ct.current_snapshot_id is None:
        return None                                      # shown "—" (decision 0018 B6)
    n = len(state.part_keys(ct))
    return f'v{ct.base_version}' + (f' + phần riêng ({n})' if n else '')


def carried_label(db: Session, ct: CampusTemplate) -> str | None:
    """The version a New row of a new cycle carries from the cycle before (BR-40.7), until the Campus HR presses Apply."""
    if ct.current_snapshot_id is not None or ct.carried_snapshot_id is None:
        return None
    n = len(state.part_keys(ct))
    return f'v{ct.base_version}' + (f' + phần riêng ({n})' if n else '')


def cycle_code(db: Session, cycle_id: int) -> str:
    return db.get(AppraisalCycle, cycle_id).cycle_code


def campus_row(db: Session, ct: CampusTemplate) -> dict:
    r = state.pending(db, ct)
    return {'org_code': ct.org_code, 'org_name': _org_name(db, ct.org_code), 'cycle_code': cycle_code(db, ct.cycle_id),
            'status': ct.status, 'base_version': ct.base_version,
            'current': current_label(db, ct), 'carried': carried_label(db, ct), 'pending_request': r.req_code if r else None,
            **stamps.out(db, ct)}


def _changes(db: Session, ct: CampusTemplate) -> tuple[list[dict], list[dict]]:
    """Items of the new version (Theo / Giữ, BR-40.3) and its other changes the campus just follows (name, description,
    designations, rubric chung)."""
    keys = state.changed_keys(db, ct)
    if not keys:
        return [], []
    cur, new = state.reference(db, ct), state.latest(db, ct.template_code)
    rows = [{'key': k, 'item': items.label(new, cur, k), 'current': items.value(cur, new, k, new=False), 'new': items.value(new, cur, k),
             'choices': ['Theo'] if k.startswith('attr:') else ['Theo', 'Giữ']} for k in keys]
    info = [c for c in diff.changes(state.version(db, ct.template_code, ct.base_version), new)
            if c['item'] in ('Tên template', 'Mô tả', 'Chức danh áp dụng', 'Cơ sở áp dụng', 'Rubric chung')]
    return rows, info


def campus_block(db: Session, actor: Actor, ct: CampusTemplate) -> dict:
    rel = campus_actions.relations(db, actor, ct.org_code)
    changes, info = _changes(db, ct)
    r = state.pending(db, ct)
    c = lock.locked_cycle(db, ct.cycle_id, clock.today(db))
    ok = state.approved(db, ct)
    return {**campus_row(db, ct), 'latest_version': state.latest_version(db, ct.template_code), 'revision': ct.revision,
            'working': cycle_of.is_working(db, ct), 'approved_request': ok.req_code if ok else None,
            'has_current': ct.current_snapshot_id is not None, 'part': ct.override_lines or [], 'changes': changes,
            'info_changes': info, 'pending_requested_at': r.requested_at.date().isoformat() if r else None,
            'lock_date': c.goal_lock_date.isoformat() if c else None,
            'allowed_actions': actions.allowed_actions(db, actor, campus_actions.CAMPUS_ALL, ct, rel),
            'blocked': actions.blocked_reasons(db, actor, campus_actions.CAMPUS_ALL, ct, rel)}


def mark(kras: list[dict], ct: CampusTemplate, changed: list[str]) -> list[dict]:
    """Chip "Riêng C02" on the campus part, change icon on items of a new version (detail tabs of the Campus HR)."""
    part, ch = set(state.part_keys(ct)), set(changed)
    for k in kras:
        k['campus_part'], k['changed'] = f'kra:{k["kra_code"]}' in part, f'kra:{k["kra_code"]}' in ch
        for p in k['kpis']:
            code = p['kpi_code']
            p['campus_part'] = f'kpi:{code}' in part
            p['rubric_campus'] = f'rubric:{code}' in part
            p['changed'] = any(f'{kind}:{code}' in ch for kind in ('kpi', 'rubric', 'attr'))
    return kras


def request_row(db: Session, actor: Actor, r: CampusRequest) -> dict:
    rel = campus_actions.relations(db, actor, r.org_code)
    t = db.get(Template, r.template_code)
    return {'req_code': r.req_code, 'template_code': r.template_code, 'template_name': t.template_name, 'org_code': r.org_code,
            'cycle_code': cycle_code(db, r.cycle_id),
            'org_name': _org_name(db, r.org_code), 'base_version': r.base_version, 'change_count': len(r.change_lines),
            'status': r.status, 'requested_by': display_name(db, r.requested_by), 'requested_at': r.requested_at.date().isoformat(),
            'reviewed_by': None if r.reviewed_by is None else display_name(db, None if r.reviewed_by == 'SYS' else r.reviewed_by),
            'reviewed_at': r.reviewed_at.date().isoformat() if r.reviewed_at else None, 'review_comment': r.review_comment,
            'allowed_actions': actions.allowed_actions(db, actor, campus_actions.REQUEST_ALL, r, rel), **stamps.out(db, r)}


def visible(db: Session, actor: Actor, sees_all: bool, org: str) -> bool:
    return sees_all or bool(campus_actions.relations(db, actor, org))


def opens_template(db: Session, sees_all: bool, code: str, org: str) -> bool:
    """Whether a request of campus `org` links to its template page: Corporate HR always; Campus HR only while the
    template is Published / Revoked and the last published version lists his campus (BR-38.9, BR-38.10). Example: C05
    dropped from TPL-NAS still reads REQ-004, but sees the name TPL-NAS without a link (the page would answer 403)."""
    if sees_all:
        return True
    t, v = db.get(Template, code), template_content.latest(db, code)
    return (t is not None and t.status in ('Published', 'Revoked') and v is not None
            and org in (v.content.get('applicable_campus_codes') or []))
