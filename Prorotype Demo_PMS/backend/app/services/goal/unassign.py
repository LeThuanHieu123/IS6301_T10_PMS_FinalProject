"""A Revoked template nobody submitted goals from is deleted (BR-38.7, decision 0021 B1): its goal sheets lose it.

Every goal sheet still Assigned from the template goes to Exception "chưa có template" (statuses.yaml Goal Sheet
delete_template, a system step like the other automatic moves): its goal lines, template, bản lúc giao and deadlines go,
History says the template was deleted, and Corporate HR is told (NO_TEMPLATE, BR-14.2). From there it is an Exception
like any other: once a template fits again the Campus HR presses Apply in menu 3 (decision 0020 B3).
Example: TPL-008 given to 8 people of C01 on 15/01, revoked and deleted on 20/01 -> 8 goal sheets in Exception."""
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core import state_machine
from app.core.context import SYSTEM
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalLine, GoalSheet
from app.services.goal import assign, match


def on_template_delete(db: Session, template_code: str) -> int:
    """Called by services/template/templates.remove before the template row goes. Returns how many went to Exception."""
    moved = 0
    q = (select(GoalSheet).where(GoalSheet.template_code == template_code, GoalSheet.status.in_(('Assigned', 'Exception')))
         .order_by(GoalSheet.goal_sheet_id))
    for gs in list(db.scalars(q)):          # a submitted goal sheet never gets here: delete is blocked (BR-38.8)
        if gs.status == 'Assigned':
            state_machine.transition(db, assign.ENTITY, gs, gs.goal_sheet_id, 'delete_template', SYSTEM, 'SYS',
                                     reason=f'{template_code} bị xóa: chưa có template (decision 0021 B1)')
            gs.exception_reason = match.NO_TEMPLATE
            gs.goal_due = gs.reapplied_at = gs.resubmit_due = None
            gs.revision += 1
            db.execute(delete(GoalLine).where(GoalLine.goal_sheet_id == gs.goal_sheet_id))
            assign.tell(db, db.get(AppraisalCycle, gs.cycle_id), gs, False, False)
            moved += 1
        gs.template_code = gs.source_snapshot_id = gs.previous_snapshot_id = gs.source_version = None
    db.flush()
    return moved
