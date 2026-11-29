"""Re-apply in the adjustment window (BR-39.4, BR-39.5, BR-15.2, DR-08; docx 5.2 E). The bản đang dùng of a campus
changes only by Apply or an approved request (BR-39.2), and only before the lock date (BR-39.6, INC-4); when it changes,
every goal sheet of that template at that campus in the running cycle that is Assigned or Goal Submitted is re-applied,
nobody excepted (Campus HR too, BR-36.9), with no approval of its own:

- lines from the new bản đang dùng; status back to Assigned (reapply_template, system task); New / Old against the
  bản the goal sheet had before (previous_snapshot_id);
- hạn Submit lại = max(goal deadline, day + goal_resubmit_days); the earlier Submit stays only in History;
- only the KPIs that changed must have their rubric opened again (decision 0020 B4);
- the employee and his L1 are told (GOAL_REAPPLIED).
A new bản đang dùng that gives the same goals (same KRA / KPI, names, weights, target, attributes, rubric) re-applies
nothing: the goal sheet only notes the new bản and History says so; status, Submit and rubric views stay (decision
0021 B2). Example: TPL-TCH v2 only adds designation DES-SRT; C01 follows v2 -> its TPL-TCH goal sheets read v2.
Example TS-27.1: TPL-NAS v2 changes the description of OPS-01; C01 Applies on 15/03/2026 -> the 8 TPL-NAS goal sheets
of C01 are Assigned, OPS-01 shows New / Old, Submit lại before 22/03/2026."""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import audit, clock, state_machine
from app.core.context import SYSTEM
from app.data.campus_tables import CampusSnapshot
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.org_tables import Employee
from app.data.template_tables import CampusTemplate
from app.services.campus import items
from app.services.goal import build, cycles, l1
from app.services.notify.send import notify

OPEN = ('Assigned', 'Goal Submitted')


def affected(db: Session, template_code: str, org: str, cycle_id: int) -> tuple[AppraisalCycle | None, list[GoalSheet]]:
    """Goal sheets of the template at the campus in the cycle of the campus row (v19: one row per cycle)."""
    c = db.get(AppraisalCycle, cycle_id)
    if c is None:
        return None, []
    q = (select(GoalSheet).where(GoalSheet.cycle_id == c.id, GoalSheet.template_code == template_code,
                                 GoalSheet.calibration_pool == org, GoalSheet.status.in_(OPEN)).order_by(GoalSheet.goal_sheet_id))
    return c, list(db.scalars(q))


def must_resubmit(db: Session, gs: GoalSheet, content: dict) -> bool:
    """Does `content` change the goals of gs? (decision 0021 B2)"""
    old = db.get(CampusSnapshot, gs.source_snapshot_id) if gs.source_snapshot_id else None
    return old is None or not build.same_goals(old.content, content)


def changed_kpis(old: dict, new: dict) -> set[str]:
    """KPIs whose line shows New / Old: added, moved, weight in KRA, rubric, attributes (decision 0020 B4)."""
    return {k.split(':', 1)[1] for k in items.diff(old, new) if k.split(':', 1)[0] in ('kpi', 'rubric', 'attr')}


def preview(db: Session, ct: CampusTemplate, content: dict) -> dict:
    """What the Campus HR is told before pressing Apply makes `content` the bản đang dùng (BR-39.5, decision 0022 B2)."""
    c, open_sheets = affected(db, ct.template_code, ct.org_code, ct.cycle_id)
    if not open_sheets:
        return {'count': 0, 'due': None, 'text': None}
    sheets = [gs for gs in open_sheets if must_resubmit(db, gs, content)]
    if not sheets:
        return {'count': 0, 'due': None,
                'text': f'{len(open_sheets)} goal sheet {ct.template_code} ở {ct.org_code} chỉ ghi bản mới: mục tiêu không đổi, '
                        'không ai phải Submit lại (decision 0021 B2)'}
    who = f'{len(sheets)} nhân viên đang có goal sheet {ct.template_code} ở {ct.org_code}'
    due = cycles.reapply_due(db, c, clock.today(db))
    return {'count': len(sheets), 'due': due.isoformat(), 'text': f'{who} sẽ phải Submit lại, hạn {due:%d/%m/%Y} (BR-39.5)'}


def _one(db: Session, c: AppraisalCycle, gs: GoalSheet, snap: CampusSnapshot, day: dt.date) -> None:
    old = db.get(CampusSnapshot, gs.source_snapshot_id)
    changed = changed_kpis(old.content, snap.content) if old else {x.kpi_code for x in build.lines(db, gs)}
    keep = {x.kpi_code: x.rubric_viewed_at for x in build.lines(db, gs) if x.kpi_code not in changed and x.rubric_viewed_at}
    state_machine.transition(db, 'Goal Sheet', gs, gs.goal_sheet_id, 'reapply_template', SYSTEM, 'SYS',
                             reason=f'Áp lại theo {build.source_label(db, snap)}')
    gs.previous_snapshot_id, gs.source_snapshot_id, gs.source_version = gs.source_snapshot_id, snap.id, build.source_label(db, snap)
    gs.reapplied_at, gs.resubmit_due = day, cycles.reapply_due(db, c, day)
    gs.goal_submitted_at = gs.goal_submitted_by = None
    gs.revision += 1
    db.flush()
    build.write_lines(db, gs, snap.content, keep)
    emp = db.get(Employee, gs.emp_code)
    told = [x for x in (gs.emp_code, l1.acting_l1(db, gs)) if x]
    notify(db, 'GOAL_REAPPLIED', told, {'nhân viên': emp.full_name, 'chu kỳ': c.cycle_code, 'hạn': f'{gs.resubmit_due:%d/%m/%Y}'},
           f'/goal-setting/{gs.goal_sheet_id}')


def _note(db: Session, gs: GoalSheet, snap: CampusSnapshot) -> None:
    """Same goals, new bản: only the label and the line order follow; New / Old of an earlier re-apply stays (0021 B2)."""
    keep = {x.kpi_code: x.rubric_viewed_at for x in build.lines(db, gs) if x.rubric_viewed_at}
    gs.source_snapshot_id, gs.source_version = snap.id, build.source_label(db, snap)
    gs.revision += 1
    db.flush()
    build.write_lines(db, gs, snap.content, keep)
    audit.log(db, entity='Goal Sheet', key=gs.goal_sheet_id, event='note_new_version', actor=SYSTEM, actor_role='SYS',
              reason=f'Ghi bản mới {gs.source_version}: mục tiêu không đổi, không phải Submit lại (decision 0021 B2)')


def on_current_change(db: Session, ct: CampusTemplate, snap: CampusSnapshot) -> int:
    """Called by services/campus/current.py each time the bản đang dùng of a campus changes. Returns how many goal sheets
    were re-applied (must Submit again)."""
    c, sheets = affected(db, ct.template_code, ct.org_code, ct.cycle_id)
    day = clock.today(db)
    redo = [gs for gs in sheets if must_resubmit(db, gs, snap.content)]
    for gs in sheets:
        if gs in redo:
            _one(db, c, gs, snap, day)
        else:
            _note(db, gs, snap)
    return len(redo)
