"""Codes of KRA, KPI and template, made by the system on the first successful save (DR-44, docx 7.1):
    KRA       KRA-<next number, 2 digits>                                  KRA-10
    KPI       <prefix of the lowest KPI code in the same KRA>-<next number of that prefix>; KRA without KPI: KPI-<n>
              (KPI mới trong KRA-04, đang có COM-03 → COM-05, vì COM-01 … COM-04 đã có)
    Template  TPL-<next number, 2 digits>                                  TPL-01
Master data codes that do not follow the pattern (TPL-TCH …) are never counted. KRA and KPI are never deleted
(PM-04 has no delete); a deleted template keeps its code in the audit log, so the code is never given again."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import codes
from app.data.library_tables import Kpi, Kra
from app.data.system_tables import AuditLog
from app.data.template_tables import Template


def new_kra_code(db: Session) -> str:
    return codes.sequence('KRA', db.scalars(select(Kra.kra_code)), 2)


def kpi_prefix(db: Session, kra_code: str) -> str:
    lowest = db.scalar(select(Kpi.kpi_code).where(Kpi.kra_code == kra_code).order_by(Kpi.kpi_code))
    return lowest.rsplit('-', 1)[0] if lowest else 'KPI'


def new_kpi_code(db: Session, kra_code: str) -> str:
    return codes.sequence(kpi_prefix(db, kra_code), db.scalars(select(Kpi.kpi_code)), 2)


def new_template_code(db: Session) -> str:
    taken = set(db.scalars(select(Template.template_code)))
    taken |= set(db.scalars(select(AuditLog.entity_key).where(AuditLog.entity == 'Template')))
    return codes.sequence('TPL', taken, 2)
