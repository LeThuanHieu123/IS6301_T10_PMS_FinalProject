"""Where a cycle stands, as other rules need it (BR-35.6, BR-35.7, BR-35.8)."""
from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet

YEAR_END_OR_LATER = ('Year-End', 'Normalization', 'Published', 'Closed')
NOT_CLOSED = ('Draft', 'Active', 'Mid-Year', 'Year-End', 'Normalization', 'Published')
RUNNING = NOT_CLOSED[1:]                                      # activated and not yet Closed


def goal_assignment_started(db: Session, cycle: AppraisalCycle) -> bool:
    """BR-35.6 / BR-35.10: has the cycle started assigning goals? From Mid-Year on it certainly has (goal setting comes
    first, sheet Appraisal_Cycle C), and a Closed cycle is read only (reviewer G4.2 F1). Draft: never. Active: as soon
    as it has a goal sheet (INC-5, menu 3), e.g. CYC-2026 C01 after the Apply of 15/01/2026 (TS-21.3)."""
    if cycle.status == 'Draft':
        return False
    if cycle.status != 'Active':
        return True
    return bool(db.scalar(select(exists(select(GoalSheet.goal_sheet_id).where(GoalSheet.cycle_id == cycle.id)))))


def cycles_with_policy(db: Session, policy_code: str) -> list[AppraisalCycle]:
    """Cycles that fixed this policy at activation (BR-35.5)."""
    return list(db.scalars(select(AppraisalCycle).where(AppraisalCycle.policy_code == policy_code)
                           .order_by(AppraisalCycle.appraisal_year, AppraisalCycle.org_code)))


def running_cycle(db: Session, c: AppraisalCycle) -> AppraisalCycle | None:
    """DR-41 (BA lead 18/11/2026, G4.2 Q1): a campus runs at most one cycle a year. Drafts may be many; a Closed cycle
    does not count. Example: CYC-2026 C01 Active, so CYC-2026B C01 stays Draft; C02 activates its own CYC-2026."""
    return db.scalar(select(AppraisalCycle).where(AppraisalCycle.org_code == c.org_code, AppraisalCycle.appraisal_year == c.appraisal_year,
                                                  AppraisalCycle.status.in_(RUNNING), AppraisalCycle.id != c.id))


def label(c: AppraisalCycle) -> str:
    return f'{c.cycle_code} {c.org_code}'
