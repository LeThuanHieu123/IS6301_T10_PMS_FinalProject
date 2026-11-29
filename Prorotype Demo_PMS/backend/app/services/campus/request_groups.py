"""Tab "Yêu cầu sửa đổi" of menu 2.2 (v18, decision 0018 B5, DR-50): a nested list, one group per template with its
requests under it (every status), for Corporate HR (every campus) and Campus HR (his campus only).

The number on the tab is the number of templates with at least one request Waiting Approval, not the number of
requests. Example 25/04/2026 (S-REQ2026): TPL-TCH (REQ-001 Approved, REQ-005 Waiting), TPL-AST (REQ-002, REQ-003),
TPL-NAS (REQ-004 Withdrawn): Corporate HR sees 3 groups and the number 1; Campus HR C04 sees TPL-AST only and 0.
Order (DR-06, campus phụ trách only first, nothing hidden): groups waiting for a campus the Corporate HR is in charge
of, then the other groups waiting, then the rest; requests newest first. v19: only the requests of the chosen cycle
(the cycle selector of 2.2, decision 0022 B2, B3)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.context import Actor
from app.data.campus_tables import CampusRequest
from app.data.config_tables import AppraisalCycle
from app.data.template_tables import Template
from app.services.access.hr_people import campuses_in_charge
from app.services.campus import views

WAITING = 'Waiting Approval'


def groups(db: Session, actor: Actor, sees_all: bool, cycle_code: str | None = None) -> dict:
    q = select(CampusRequest).order_by(CampusRequest.req_code.desc())
    if cycle_code:
        q = q.where(CampusRequest.cycle_id.in_(select(AppraisalCycle.id).where(AppraisalCycle.cycle_code == cycle_code)))
    reqs = [r for r in db.scalars(q) if views.visible(db, actor, sees_all, r.org_code)]
    mine = set(campuses_in_charge(db, actor.emp_code)) if sees_all else set()
    by_tpl: dict[str, list[CampusRequest]] = {}
    for r in reqs:
        by_tpl.setdefault(r.template_code, []).append(r)
    out = []
    for code, rs in by_tpl.items():
        t = db.get(Template, code)
        waiting = [r for r in rs if r.status == WAITING]
        rank = 0 if any(r.org_code in mine for r in waiting) else 1 if waiting else 2
        out.append((rank, code, {'template_code': code, 'template_name': t.template_name, 'template_status': t.status,
                                 'version': t.version, 'waiting': len(waiting), 'request_count': len(rs),
                                 'template_open': views.opens_template(db, sees_all, code, rs[0].org_code),
                                 'requests': [views.request_row(db, actor, r) for r in rs]}))
    out.sort(key=lambda x: (x[0], x[1]))
    return {'waiting_templates': sum(1 for _, _, g in out if g['waiting']), 'groups': [g for _, _, g in out]}
