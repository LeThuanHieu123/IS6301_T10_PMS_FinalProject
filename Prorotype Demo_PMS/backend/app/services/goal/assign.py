"""Automatically Assign Goal (SP3, system task, BR-13.1, BR-32.2), run when the Campus HR presses Apply at menu 2.2
(Apply Template Library to Employee, SP2 → SP3; v19 decision 0022 B1). Menu 3 has no Apply button.

- Who gets a goal sheet: employees of the campus, Active, designation PMS eligible = Y, with an Active account, without a
  goal sheet in the cycle (BR-13.1). Goal sheets of the Campus HR are included (BR-36.9).
- Every Apply looks at the whole campus in the cycle of the template (match.py): Assigned from the bản đang dùng,
  Exception (no template / two templates), or not given yet when the one template that fits is not Applied at the campus
  (no goal sheet). Exceptions are looked at again: one that now fits a single applied template goes to Assigned.
- Notifications: GOAL_ASSIGNED to every person who gets goals; NO_TEMPLATE to Corporate HR (campus phụ trách, else all)
  and to the Campus HR of the campus (the goal sheet of a Campus HR: Corporate HR only), for every person who newly lands
  in "chưa có template" (BR-14.2, decision 0022 B4, 0023 B3).
- The system does it (actor SYS in the audit log); the row stamps carry the user who pressed (core/stamps.py).
Example: 14/01/2026 C01 presses Apply on TPL-TCH: every Teacher of C01 gets GS-2026-0xx from TPL-TCH v1 (hạn 28/02)."""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import clock, state_machine
from app.core.context import SYSTEM
from app.core.roles import campus_hr_codes
from app.data.access_tables import UserAccount
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.org_tables import Designation, Employee
from app.data.template_tables import CampusTemplate
from app.services.access.hr_people import campus_hr, corporate_hr_for_campus
from app.services.goal import build, cycles, match
from app.services.notify.send import notify

ENTITY = 'Goal Sheet'


def eligible(db: Session, emp: Employee) -> bool:
    """Active, PMS eligible designation, Active account (BR-13.1)."""
    d = db.get(Designation, emp.designation_code)
    acc = db.scalar(select(UserAccount).where(UserAccount.emp_code == emp.emp_code))
    return emp.status == 'Active' and d is not None and d.pms_eligible == 'Y' and acc is not None and acc.status == 'Active'


def sheet_of(db: Session, c: AppraisalCycle, emp_code: str) -> GoalSheet | None:
    return db.scalar(select(GoalSheet).where(GoalSheet.cycle_id == c.id, GoalSheet.emp_code == emp_code))


def campus_people(db: Session, c: AppraisalCycle) -> list[Employee]:
    q = select(Employee).where(Employee.org_code == c.org_code).order_by(Employee.emp_code)
    return [e for e in db.scalars(q) if eligible(db, e)]


def _new_sheet(db: Session, c: AppraisalCycle, emp: Employee) -> GoalSheet:
    gs = GoalSheet(goal_sheet_id=build.sheet_code(db, c.appraisal_year, emp.emp_code), cycle_id=c.id, cycle_code=c.cycle_code,
                   emp_code=emp.emp_code, l1_emp_code=emp.reports_to, calibration_pool=c.org_code, status=None)
    db.add(gs)
    return gs


def give(db: Session, c: AppraisalCycle, gs: GoalSheet, m: match.Match, event: str, day: dt.date, reason: str | None = None) -> bool:
    """Move a new or Exception goal sheet along the match. True when the person got goals (Assigned)."""
    if m.snapshot is None:
        if gs.status == 'Exception':
            if m.reason != match.NOT_APPLIED:
                gs.exception_reason = m.reason                   # still an Exception, maybe for another reason now
            return False
        state_machine.transition(db, ENTITY, gs, gs.goal_sheet_id, event, SYSTEM, 'SYS', to='Exception', reason=m.note)
        gs.exception_reason = m.reason
        db.flush()
        return False
    state_machine.transition(db, ENTITY, gs, gs.goal_sheet_id, event, SYSTEM, 'SYS', to='Assigned', reason=reason)
    snap = m.snapshot
    gs.template_code, gs.source_snapshot_id, gs.source_version = snap.template_code, snap.id, build.source_label(db, snap)
    gs.exception_reason, gs.goal_due = None, cycles.goal_due(db, c, day)
    db.flush()
    build.write_lines(db, gs, snap.content)
    return True


def no_template_to(db: Session, c: AppraisalCycle, emp_code: str) -> list[str]:
    """Corporate HR of the campus and its Campus HR (decision 0022 B4); never the person himself. The goal sheet of a Campus
    HR: Corporate HR only, like RESUBMIT_OVERDUE (DR-29), since no Campus HR opens another one's goal sheet (BR-36.9,
    decision 0023 B3). Example: GS-2026-050 (Campus HR C03) -> Corporate HR in charge of C03, not EMP-077."""
    hr = [] if emp_code in campus_hr_codes(db) else campus_hr(db, c.org_code)
    return sorted({x for x in corporate_hr_for_campus(db, c.org_code) + hr if x != emp_code})


def tell(db: Session, c: AppraisalCycle, gs: GoalSheet, got_goals: bool, was_no_template: bool) -> None:
    emp = db.get(Employee, gs.emp_code)
    link = f'/goal-setting/{gs.goal_sheet_id}'
    if got_goals:
        notify(db, 'GOAL_ASSIGNED', [gs.emp_code], {'chu kỳ': c.cycle_code, 'hạn': f'{gs.goal_due:%d/%m/%Y}'}, link)
    elif gs.exception_reason == match.NO_TEMPLATE and not was_no_template:
        notify(db, 'NO_TEMPLATE', no_template_to(db, c, gs.emp_code),
               {'nhân viên': f'{emp.full_name} ({emp.emp_code})', 'campus': c.org_code, 'chu kỳ': c.cycle_code}, link)


def assign_one(db: Session, c: AppraisalCycle, emp: Employee, event: str, reason: str | None = None) -> GoalSheet | None:
    """Give one person a goal sheet (a person who joins later, BR-13.2). None while his template is not Applied."""
    day = clock.today(db)                              # every query before the new row exists: its status is set by
    m = match.resolve(db, emp, c.id)                   # the transition, a query in between would flush it without one
    if m.reason == match.NOT_APPLIED:
        return None
    gs = _new_sheet(db, c, emp)
    got = give(db, c, gs, m, event, day, reason)
    tell(db, c, gs, got, False)
    return gs


def plan(db: Session, c: AppraisalCycle, applying: int | None = None) -> list[tuple[Employee, GoalSheet | None, match.Match]]:
    out = []
    for emp in campus_people(db, c):
        gs = sheet_of(db, c, emp.emp_code)
        if gs is None or gs.status == 'Exception':
            out.append((emp, gs, match.resolve(db, emp, c.id, applying)))
    return out


def _person(emp: Employee, m: match.Match) -> dict:
    return {'emp_code': emp.emp_code, 'name': emp.full_name, 'note': m.note}


def preview(db: Session, ct: CampusTemplate) -> dict:
    """What pressing Apply on ct does to the goal sheets of the campus (confirm box, BR-39.5): who gets goals (by
    template), who lands in "trùng template" / "chưa có template", who waits for another template to be Applied."""
    c = db.get(AppraisalCycle, ct.cycle_id)
    day = clock.today(db)
    out = {'cycle': c.cycle_code, 'org_code': c.org_code, 'assign': [], 'assign_total': 0, 'resolved': 0, 'multiple': [],
           'no_template': [], 'not_applied': 0, 'goal_due': None, 'blocked': None}
    blocked = cycles.assign_block(c, day)
    if blocked:
        out['blocked'] = blocked[1]
        return out
    by_template: dict[str, int] = {}
    for emp, gs, m in plan(db, c, ct.id):
        if m.snapshot is not None or m.will_apply:
            code = m.snapshot.template_code if m.snapshot else ct.template_code
            by_template[code] = by_template.get(code, 0) + 1
            out['resolved'] += gs is not None
        elif m.reason == match.NOT_APPLIED:
            out['not_applied'] += 1
        else:
            out['multiple' if m.reason == match.MULTIPLE else 'no_template'].append(_person(emp, m))
    out['assign'] = [{'template_code': k, 'count': v} for k, v in sorted(by_template.items())]
    out['assign_total'] = sum(by_template.values())
    out['goal_due'] = cycles.goal_due(db, c, day).isoformat()
    return out


def on_apply(db: Session, ct: CampusTemplate, who: str) -> int:
    """Called by services/campus/apply after the bản đang dùng changed: give goals across the campus in the cycle.
    Returns how many people got goals now."""
    c = db.get(AppraisalCycle, ct.cycle_id)
    day = clock.today(db)
    if cycles.assign_block(c, day) is not None:
        return 0
    got_total = 0
    for emp, gs, m in plan(db, c):
        if gs is None and m.reason == match.NOT_APPLIED:
            continue                                            # template not Applied at the campus yet: not given
        was_no_template = gs is not None and gs.exception_reason == match.NO_TEMPLATE
        sheet = gs or _new_sheet(db, c, emp)
        got = give(db, c, sheet, m, 'auto_assign_goal', day, f'Apply Template Library to Employee ({ct.template_code}): {who}')
        tell(db, c, sheet, got, was_no_template)
        got_total += got
    db.flush()
    return got_total
