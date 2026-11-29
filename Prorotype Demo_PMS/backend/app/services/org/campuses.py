"""The campuses of the group (Org_Unit type Campus, Active): C01 - C05 in the master data. Used by menu 2.2 for the
choices of Cơ sở áp dụng (v18, BR-38.9)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.org_tables import OrgUnit


def active_campuses(db: Session) -> list[str]:
    q = select(OrgUnit.org_code).where(OrgUnit.org_type == 'Campus', OrgUnit.status == 'Active').order_by(OrgUnit.org_code)
    return list(db.scalars(q))
