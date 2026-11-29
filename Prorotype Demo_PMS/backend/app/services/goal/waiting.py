"""People waiting for the campus to press Apply (decision 0022 B1, 0023 B2): eligible employees of a campus with no goal
sheet in the cycle because the one template that fits them is not Applied at the campus yet ("Chưa giao"). Used by the
reminder TEMPLATE_APPLY_REMINDER (apply_reminder.py) and the notice on the list of menu 2.2 for the Campus HR.
Example: 25/02/2026, C03 pressed Apply on every template but TPL-NAS -> {'TPL-NAS': ['EMP-050', 'EMP-077']}."""
from sqlalchemy.orm import Session

from app.core import clock
from app.core.context import Actor
from app.data.config_tables import AppraisalCycle
from app.services.goal import assign, cycles, match


def by_template(db: Session, c: AppraisalCycle) -> dict[str, list[str]]:
    """{template code: employees waiting for it}, only while the cycle still gives goals (until the Mid-Year close)."""
    if cycles.assign_block(c, clock.today(db)) is not None:
        return {}
    out: dict[str, list[str]] = {}
    for emp in assign.campus_people(db, c):
        if assign.sheet_of(db, c, emp.emp_code) is None:
            m = match.resolve(db, emp, c.id)
            if m.reason == match.NOT_APPLIED:
                out.setdefault(m.candidates[0], []).append(emp.emp_code)
    return dict(sorted(out.items()))


def for_campus_hr(db: Session, actor: Actor, campus_view: bool, cycle_code: str | None) -> list[dict]:
    """Notice of the list of 2.2 for a Campus HR: [{template_code, count}] of his campus in the chosen cycle (counts
    only, so the goal sheets of another Campus HR stay hidden, BR-36.9). Corporate HR: none."""
    if not campus_view or not actor.org_code or not cycle_code:
        return []
    c = cycles.running(db, actor.org_code)
    if c is None or c.cycle_code != cycle_code:
        return []
    return [{'template_code': code, 'count': len(people)} for code, people in by_template(db, c).items()]
