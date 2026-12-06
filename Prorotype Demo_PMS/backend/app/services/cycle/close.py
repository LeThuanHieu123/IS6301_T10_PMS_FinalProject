"""Đóng chu kỳ at menu 8.2 (PM-41, Q-06; statuses.yaml close_cycle Published → Closed; BR-39.9). One cycle = one campus =
one pool, so "every pool of the cycle published" is the cycle being Published. Until it is Closed the lock of BR-39.6 still
holds (Campus HR does not Apply nor send requests; services/campus keeps checking the cycle, not its stage)."""
from sqlalchemy.orm import Session

from app.core import actions, state_machine
from app.core.actions import Action
from app.core.context import Actor
from app.data.config_tables import AppraisalCycle


def _guard(db: Session, actor: Actor, g, c: AppraisalCycle):
    if c.status != 'Published':
        return 'PM-41', 'Chỉ đóng được chu kỳ khi campus đã publish (status Published)'
    return None


CLOSE = Action('close', 'PM-41', 'X', _guard)


def close(db: Session, actor: Actor, c: AppraisalCycle, relations: set[str]) -> None:
    actions.ensure(db, actor, CLOSE, c, relations)
    state_machine.transition(db, 'Appraisal Cycle', c, f'{c.cycle_code} {c.org_code}', 'close_cycle', actor, 'CHR')
    db.flush()
