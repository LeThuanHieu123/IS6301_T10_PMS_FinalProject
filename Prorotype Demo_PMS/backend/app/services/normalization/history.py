"""Tab "Lịch sử chuẩn hóa" of menu 4 (review G4.8 lượt 0 Q4): every round of every Normalization Record of a pool, read
from the audit log (choose_level / redo carry "Vòng n · mức: lý do"; publish_pool = Confirmed), newest first."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.config_tables import AppraisalCycle
from app.data.org_tables import Employee, OrgUnit
from app.data.system_tables import AuditLog
from app.services.normalization import pool as P
from app.services.org.people import display_name

ROUND_EVENTS = ('choose_level', 'redo', 'publish_pool')


def rows(db: Session, c: AppraisalCycle) -> list[dict]:
    q = (select(AuditLog).where(AuditLog.entity == 'Normalization Record', AuditLog.entity_key.like(f'{c.id}/%'),
                                AuditLog.event.in_(ROUND_EVENTS)).order_by(AuditLog.biz_at.desc(), AuditLog.id.desc()))
    out = []
    for a in db.scalars(q):
        _, scope, target = a.entity_key.split('/', 2)
        who = db.get(Employee, target) if scope == 'Employee' else db.get(OrgUnit, target)
        note = a.reason
        parts = note.split(' ', 4) if note and note.startswith('Vòng ') else None      # Vòng n · NL-M15 Scale Down 15% …
        rec = P.person_records(db, c).get(target) if scope == P.PERSON else P.pool_record(db, c)
        out.append({'round_no': int(parts[1]) if parts else (rec.round_no if rec else None),
                    'level_code': parts[3] if parts else (rec.level_code if rec else None), 'scope_type': scope, 'target': target,
                    'target_name': (who.full_name if scope == 'Employee' else who.org_name) if who else target,
                    'event': a.event, 'note': note, 'by': display_name(db, a.actor_emp), 'at': a.biz_at.isoformat(),
                    'status': 'Confirmed' if a.event == 'publish_pool' else 'Applied'})   # Draft lives only inside the command
    return out
