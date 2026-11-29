"""History tab of a cycle (menu 8.2): create / clone, edits, activation and every stage change by the System, from
the audit log, oldest first."""
from sqlalchemy.orm import Session

from app.core import audit
from app.data.config_tables import AppraisalCycle
from app.services.cycle.cycles import ENTITY, key
from app.services.org.people import display_name


def history(db: Session, c: AppraisalCycle) -> list[dict]:
    return [{'event': a.event, 'from_status': a.from_status, 'to_status': a.to_status, 'reason': a.reason,
             'by': display_name(db, a.actor_emp), 'biz_date': a.biz_date.isoformat()}
            for a in audit.history(db, ENTITY, key(c))]
