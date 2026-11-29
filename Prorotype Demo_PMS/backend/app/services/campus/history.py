"""History tab of a template for the Campus HR (v18, decision 0018 B5.4, DR-51): the times the bản đang dùng of his
campus changed (every Apply, v19), each with what changed (New / Old) against the bản đang dùng before it (or the bản
gốc version it started from), one line "Nhận version vN" per version the campus received, and one line per request
approved (it waits for Apply, decision 0022 B2; TS-39.2). No edit log of the Corporate HR (that is his own History); other
requests are in tab Yêu cầu sửa đổi (a request rejected or withdrawn does not change the bản đang dùng).
Each line of a request or an Apply names its cycle (review CR020_1 F5).
Example C02, TPL-TCH: 05/01/2026 Nhận version v1; 10/01/2026 REQ-001 được duyệt (CYC-2026); 14/01/2026 Apply bản đã duyệt
REQ-001 (CYC-2026)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.campus_tables import CampusRequest, CampusSnapshot
from app.data.config_tables import AppraisalCycle
from app.data.template_tables import CampusTemplate
from app.services.org.people import display_name
from app.services.template import content, diff


def cycle_code(db: Session, cycle_id: int) -> str:
    return db.get(AppraisalCycle, cycle_id).cycle_code


def history(db: Session, ct: CampusTemplate) -> list[dict]:
    out, versions = [], {}
    for v in content.versions(db, ct.template_code):
        versions[v.version] = v.content
        if ct.org_code in (v.content.get('applicable_campus_codes') or []):
            out.append({'kind': 'version', 'version': v.version, 'by': display_name(db, v.published_by),
                        'biz_date': v.published_at.date().isoformat(), 'at': v.published_at.isoformat(), 'reason': None,
                        'event': f'Nhận version v{v.version} (Corporate HR publish)', 'changes': []})
    q = select(CampusSnapshot).where(CampusSnapshot.template_code == ct.template_code, CampusSnapshot.org_code == ct.org_code)
    prev = None
    for s in db.scalars(q.order_by(CampusSnapshot.id)):
        before = prev if prev is not None else versions.get(s.base_version)
        out.append({'kind': 'campus', 'version': s.base_version, 'by': display_name(db, s.created_by),
                    'biz_date': s.created_at.date().isoformat(), 'at': s.created_at.isoformat(), 'reason': None,
                    'event': f'{s.reason} · bản đang dùng của {ct.org_code} đổi', 'changes': diff.changes(before, s.content)})
        prev = s.content
    q = select(CampusRequest).where(CampusRequest.template_code == ct.template_code, CampusRequest.org_code == ct.org_code,
                                    CampusRequest.status == 'Approved')
    for r in db.scalars(q):
        out.append({'kind': 'request', 'version': r.base_version, 'by': display_name(db, r.reviewed_by),
                    'biz_date': r.reviewed_at.date().isoformat(), 'at': r.reviewed_at.isoformat(), 'reason': r.review_comment,
                    'event': f'{r.req_code} được duyệt ({cycle_code(db, r.cycle_id)})', 'changes': []})
    return sorted(out, key=lambda r: r['at'])
