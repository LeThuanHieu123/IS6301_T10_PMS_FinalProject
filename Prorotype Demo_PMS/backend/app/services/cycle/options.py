"""Options of the selectors at the top of 2.2 and menu 3 (decision 0024 B1): the cycle selector shows the cycle name
inside the box ("Appraisal Year 2026", like the sample UI), the campus selector of Corporate HR shows code and name."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.config_tables import AppraisalCycle
from app.data.org_tables import OrgUnit


def cycle_options(db: Session, codes: list[str], org: str | None = None) -> list[dict]:
    """[{code, name}] in the order of `codes`. A code is shared by the campuses (CYC-2026 of C01 ... C05): the name is
    the one of the reader's campus when it has that cycle, else of the first campus."""
    out = []
    for code in codes:
        q = select(AppraisalCycle.org_code, AppraisalCycle.cycle_name).where(AppraisalCycle.cycle_code == code).order_by(AppraisalCycle.org_code)
        rows = db.execute(q).all()
        name = next((n for o, n in rows if o == org), rows[0][1] if rows else code)
        out.append({'code': code, 'name': name})
    return out


def campus_options(db: Session, orgs: list[str]) -> list[dict]:
    """[{code, name}] of these campuses, in code order."""
    names = dict(db.execute(select(OrgUnit.org_code, OrgUnit.org_name).where(OrgUnit.org_code.in_(orgs))).all())
    return [{'code': o, 'name': names.get(o, o)} for o in sorted(orgs)]
