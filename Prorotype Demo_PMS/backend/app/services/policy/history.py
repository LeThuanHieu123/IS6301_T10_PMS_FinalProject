"""History tab of a policy (BR-35.9): one line per saved version (fields Old -> New, reason) and one line per
switch on / off event (no version). Oldest first."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import audit
from app.data.config_tables import AppraisalPolicyVersion
from app.services.org.people import display_name
from app.services.policy import fields

EVENT_TEXT = {'toggle_on': 'Bật (Inactive → Active)', 'toggle_off': 'Tắt (Active → Inactive)'}


def history(db: Session, code: str) -> list[dict]:
    out, prev = [], None
    for v in db.scalars(select(AppraisalPolicyVersion).where(AppraisalPolicyVersion.policy_code == code)
                        .order_by(AppraisalPolicyVersion.version)):
        out.append({'kind': 'version', 'version': v.version, 'by': display_name(db, v.saved_by), 'biz_date': v.biz_date.isoformat(),
                    'at': v.biz_at.isoformat(), 'reason': v.change_reason, 'event': None,
                    'changes': fields.changes(prev, v.values)})
        prev = v.values
    for a in audit.history(db, 'Appraisal Policy', code):
        if a.event in EVENT_TEXT:
            out.append({'kind': 'event', 'version': None, 'by': display_name(db, a.actor_emp), 'biz_date': a.biz_date.isoformat(),
                        'at': a.biz_at.isoformat(), 'reason': None, 'event': EVENT_TEXT[a.event], 'changes': []})
    return sorted(out, key=lambda r: r['at'])
