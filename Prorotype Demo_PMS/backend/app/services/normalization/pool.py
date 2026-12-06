"""Who is in a pool (BR-25.1, BR-19.2, BR-13.4, BR-13.5, BR-44.4; brief INC-08 "INC-8" Khái niệm "Pool"). One pool = one
campus = one cycle of that campus (statuses.yaml publish_pool). In the pool: goal sheets of the cycle that are
Pre-Normalized or Normalized (the L1 submitted; self submitted or locked at 5B) of an Active employee, and after publish the
Published ones (a person who leaves after publish keeps his result). Waiting for the L1: YE Self-Rated / YE Self-Missing /
YE Manager-Rated of an Active employee. Missing: YE Manager-Missing. Academic and Non-Academic share the pool."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFound, RuleError
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.norm_tables import NormalizationRecord
from app.data.org_tables import Employee

IN_POOL = ('Pre-Normalized', 'Normalized')
WAITING = ('YE Self-Rated', 'YE Self-Missing', 'YE Manager-Rated')
MISSING = 'YE Manager-Missing'
POOL, PERSON = 'Pool', 'Employee'
BOARD_STAGES = ('Normalization', 'Published', 'Closed')


def cycle(db: Session, cycle_id: int) -> AppraisalCycle:
    c = db.get(AppraisalCycle, cycle_id)
    if c is None:
        raise NotFound('Không có chu kỳ chuẩn hóa này của campus')
    return c


def sheets(db: Session, c: AppraisalCycle) -> list[tuple[GoalSheet, Employee]]:
    q = (select(GoalSheet, Employee).join(Employee, Employee.emp_code == GoalSheet.emp_code)
         .where(GoalSheet.cycle_id == c.id).order_by(GoalSheet.emp_code))
    return [(gs, e) for gs, e in db.execute(q).all()]


def split(db: Session, c: AppraisalCycle) -> dict[str, list[tuple[GoalSheet, Employee]]]:
    out: dict[str, list] = {'members': [], 'waiting': [], 'missing': []}
    for gs, e in sheets(db, c):
        active = e.status == 'Active'
        if gs.status == 'Published' or (gs.status in IN_POOL and active):        # BR-13.5: Inactive before publish = out
            out['members'].append((gs, e))
        elif gs.status in WAITING and active:
            out['waiting'].append((gs, e))
        elif gs.status == MISSING:
            out['missing'].append((gs, e))
    return out


def members(db: Session, c: AppraisalCycle) -> list[GoalSheet]:
    return [gs for gs, _ in split(db, c)['members']]


def pool_record(db: Session, c: AppraisalCycle) -> NormalizationRecord | None:
    return db.scalar(select(NormalizationRecord).where(NormalizationRecord.cycle_id == c.id,
                                                       NormalizationRecord.scope_type == POOL))


def person_records(db: Session, c: AppraisalCycle) -> dict[str, NormalizationRecord]:
    rows = db.scalars(select(NormalizationRecord).where(NormalizationRecord.cycle_id == c.id,
                                                        NormalizationRecord.scope_type == PERSON))
    return {r.pool_or_emp: r for r in rows}


def records(db: Session, c: AppraisalCycle) -> list[NormalizationRecord]:
    return list(db.scalars(select(NormalizationRecord).where(NormalizationRecord.cycle_id == c.id)
                           .order_by(NormalizationRecord.scope_type.desc(), NormalizationRecord.pool_or_emp)))


def revision(db: Session, c: AppraisalCycle) -> int:
    """Revision of the normalization of a pool: Σ round_no of its records; every level applied (pool or person, first time
    or redo) raises it by one, publish ends the work (review G4.8 lượt 1 F1)."""
    return sum(r.round_no for r in records(db, c))


def check_revision(db: Session, c: AppraisalCycle, rev: int | None) -> None:
    """DR-05 on menu 4: a command sent from a board that another Corporate HR changed since is refused. No revision sent
    (scenarios, services) = no check; the screen always sends it."""
    now = revision(db, c)
    if rev is not None and rev != now:
        raise RuleError('DR-05', f'Campus {c.org_code} vừa được Corporate HR khác chuẩn hóa (lần {now}, bạn đang xem lần {rev}): '
                                 'tải lại board để xem mức mới rồi làm lại (DR-05).')


def cycle_years(db: Session) -> list[tuple[str, int]]:
    """(cycle code, year) of the cycles some campus opened (not Draft), newest first: the selector "Chu kỳ" (CR-033 B8)."""
    q = (select(AppraisalCycle.cycle_code, AppraisalCycle.appraisal_year).where(AppraisalCycle.status != 'Draft').distinct()
         .order_by(AppraisalCycle.appraisal_year.desc(), AppraisalCycle.cycle_code))
    return [(code, year) for code, year in db.execute(q).all()]


def cycles_of_year(db: Session, year: int) -> list[AppraisalCycle]:
    return list(db.scalars(select(AppraisalCycle).where(AppraisalCycle.appraisal_year == year)
                           .order_by(AppraisalCycle.org_code)))
