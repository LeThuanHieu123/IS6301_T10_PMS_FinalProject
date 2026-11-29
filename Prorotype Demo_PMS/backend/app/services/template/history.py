"""History tab of a template (Menu_Structure 2.2): one line per published version with what changed against the
version before (New / Old), and one line per event of the audit log (create, revoke with its reason). Newest last.
Campus requests (REQ-…) join this tab in INC-4."""
from sqlalchemy.orm import Session

from app.core import audit
from app.services.org.people import display_name
from app.services.template import content, diff

EVENT_TEXT = {'create_template': 'Tạo template (Draft)', 'revoke_template': 'Revoke (Published → Revoked)'}


def history(db: Session, code: str) -> list[dict]:
    out, prev = [], None
    for v in content.versions(db, code):
        out.append({'kind': 'version', 'version': v.version, 'by': display_name(db, v.published_by),
                    'biz_date': v.published_at.date().isoformat(), 'at': v.published_at.isoformat(), 'reason': None,
                    'event': f'Publish v{v.version}', 'changes': diff.changes(prev, v.content)})
        prev = v.content
    for a in audit.history(db, 'Template', code):
        if a.event in EVENT_TEXT:
            out.append({'kind': 'event', 'version': None, 'by': display_name(db, a.actor_emp), 'biz_date': a.biz_date.isoformat(),
                        'at': a.biz_at.isoformat(), 'reason': a.reason, 'event': EVENT_TEXT[a.event], 'changes': []})
    return sorted(out, key=lambda r: r['at'])
