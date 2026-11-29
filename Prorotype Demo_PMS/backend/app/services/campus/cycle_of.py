"""Which cycle the template at a campus belongs to (v19, decision 0022 B2: one row per template + campus + cycle).

- The cycle a campus works on at 2.2 is its newest running cycle (activated, not Closed; the latest year if two
  overlap, e.g. 01/2027: CYC-2026 still in Normalization and CYC-2027 Active -> CYC-2027). Only that cycle changes
  (Apply, propose, Withdraw, approve); older cycles are only looked at.
- The cycle selector (bộ lọc chủ đạo) sends a cycle code: CYC-2026 means the CYC-2026 of each campus.
- No running cycle (between Closed and the next activation): the newest cycle that has rows, only looked at."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.config_tables import AppraisalCycle
from app.data.template_tables import CampusTemplate
from app.services.cycle.stage import RUNNING


def working(db: Session, org: str) -> AppraisalCycle | None:
    q = (select(AppraisalCycle).where(AppraisalCycle.org_code == org, AppraisalCycle.status.in_(RUNNING))
         .order_by(AppraisalCycle.appraisal_year.desc(), AppraisalCycle.id.desc()))
    return db.scalars(q).first()


def by_code(db: Session, org: str, cycle_code: str) -> AppraisalCycle | None:
    q = (select(AppraisalCycle).where(AppraisalCycle.org_code == org, AppraisalCycle.cycle_code == cycle_code)
         .order_by(AppraisalCycle.id.desc()))
    return db.scalars(q).first()


def newest_with_rows(db: Session, org: str) -> AppraisalCycle | None:
    q = (select(AppraisalCycle).join(CampusTemplate, CampusTemplate.cycle_id == AppraisalCycle.id)
         .where(AppraisalCycle.org_code == org).order_by(AppraisalCycle.appraisal_year.desc(), AppraisalCycle.id.desc()))
    return db.scalars(q).first()


def pick(db: Session, org: str, cycle_code: str | None = None) -> AppraisalCycle | None:
    """The cycle shown for a campus: the one asked for, else the working cycle, else the newest one with rows."""
    if cycle_code:
        return by_code(db, org, cycle_code)
    return working(db, org) or newest_with_rows(db, org)


def is_working(db: Session, ct: CampusTemplate) -> bool:
    c = working(db, ct.org_code)
    return c is not None and c.id == ct.cycle_id


def codes(db: Session, orgs: list[str]) -> list[str]:
    """Cycle codes of the selector for these campuses (newest first), cycles that have rows or are running."""
    q = (select(AppraisalCycle.cycle_code, AppraisalCycle.appraisal_year).where(AppraisalCycle.org_code.in_(orgs))
         .where(AppraisalCycle.status.in_(RUNNING) | AppraisalCycle.id.in_(select(CampusTemplate.cycle_id)))
         .distinct().order_by(AppraisalCycle.appraisal_year.desc(), AppraisalCycle.cycle_code.desc()))
    return [code for code, _ in db.execute(q)]
