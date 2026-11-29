"""Manually Re-Assign Goal (SP3, docx 4.5; BR-14.1, PM-16, DR-24, DR-29): a goal sheet Exception "trùng template" gets
the template the Campus HR picks among the ones that fit, from the bản đang dùng of the campus. Campus HR does it for his
campus, except goal sheets of a Campus HR, which Corporate HR does. Until the end of the Mid-Year close (31/07).
Example TS-08.1: DES-SRT is in TPL-SRT and TPL-TCH, so EMP-047 (C03) is an Exception; Campus HR C03 picks TPL-SRT."""
from sqlalchemy.orm import Session

from app.core import actions, clock, state_machine
from app.core.context import Actor
from app.core.errors import RuleError
from app.data.campus_tables import CampusSnapshot
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.org_tables import Employee
from app.services.goal import assign, build, cycles, goal_actions, match
from app.services.goal.submit import check_revision


def choices(db: Session, gs: GoalSheet) -> list[dict]:
    """Templates the Campus HR may pick: the ones that fit now, each with its bản đang dùng at the campus."""
    out = []
    for ct in match.fitting(db, db.get(Employee, gs.emp_code), gs.cycle_id):
        snap = db.get(CampusSnapshot, ct.current_snapshot_id) if ct.current_snapshot_id else None
        lines = build.lines_of(snap.content) if snap else []
        out.append({'template_code': ct.template_code, 'source_version': build.source_label(db, snap) if snap else None,
                    'kra_count': len({x['kra_code'] for x in lines}), 'kpi_count': len(lines),
                    'blocked': None if snap else f'{ct.template_code} chưa Apply ở {ct.org_code}: campus bấm Apply ở menu 2.2 trước'})
    return out


def reassign(db: Session, actor: Actor, gs: GoalSheet, template_code: str, rev: int | None, check: bool) -> dict:
    check_revision(gs, rev)
    g = actions.ensure(db, actor, goal_actions.REASSIGN, gs, goal_actions.relations(db, actor, gs))
    pick = next((x for x in choices(db, gs) if x['template_code'] == template_code), None)
    if pick is None:
        raise RuleError('BR-14.1', f'{template_code} không nằm trong các template đang trùng của goal sheet này',
                        {'template_code': 'Chọn một template đang trùng'})
    if pick['blocked']:
        raise RuleError('BR-14.1', pick['blocked'], {'template_code': pick['blocked']})
    if check:
        return {'goal_sheet_id': gs.goal_sheet_id, **pick}
    c = db.get(AppraisalCycle, gs.cycle_id)
    ct = match.campus_row(db, template_code, gs.calibration_pool, gs.cycle_id)
    snap = db.get(CampusSnapshot, ct.current_snapshot_id)
    day = clock.today(db)
    state_machine.transition(db, assign.ENTITY, gs, gs.goal_sheet_id, 'manual_reassign_goal', actor, g.role, to='Assigned',
                             reason=f'Giao lại thủ công: chọn {template_code}')
    gs.template_code, gs.source_snapshot_id, gs.source_version = template_code, snap.id, build.source_label(db, snap)
    gs.exception_reason, gs.goal_due = None, cycles.goal_due(db, c, day)
    gs.revision += 1
    db.flush()
    build.write_lines(db, gs, snap.content)
    assign.tell(db, c, gs, True, False)
    return {'goal_sheet_id': gs.goal_sheet_id, **pick}


def reassign_many(db: Session, actor: Actor, sheets: list[tuple[GoalSheet, int | None]], template_code: str, check: bool) -> list[dict]:
    """Giao lại template for several rows "trùng template" at once (menu 3, decision 0022 B3): each row is checked as one
    reassign (BR-14.1, PM-16, DR-05); one refused row refuses all, nothing is saved."""
    if not sheets:
        raise RuleError('BR-14.1', 'Chọn ít nhất một dòng trùng template', {'sheets': 'Chọn ít nhất một dòng'})
    for gs, rev in sheets:
        reassign(db, actor, gs, template_code, rev, True)
    return [reassign(db, actor, gs, template_code, rev, check) for gs, rev in sheets]
