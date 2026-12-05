"""Buttons of menu 4, one Action each (core/actions.py); only Corporate HR holds the rows (PM-33 X, PM-34 X, PM-36 U):
- apply_pool / apply_person (PM-33): the cycle of the campus is in Normalization (after publish the board is read-only);
- publish (PM-34, BR-44.5, DR-25): nobody of the pool still waits for the L1 (YE Self-Rated / YE Self-Missing of an Active
  employee: the L1 may still submit until the latest date) and nobody is still Pre-Normalized (no level yet). A pool with
  nobody in it may be published (review G4.8 lượt 0 F8); there is no date block (Q-01)."""
from sqlalchemy.orm import Session

from app.core.actions import Action
from app.core.context import Actor
from app.core.permissions import Granted
from app.data.config_tables import AppraisalCycle
from app.services.normalization import pool as P


def _open(db: Session, actor: Actor, g: Granted, c: AppraisalCycle):
    if c.status in ('Published', 'Closed'):
        return 'BR-24.1', f'Pool {c.org_code} đã publish: không chuẩn hóa lại được'
    if c.status != 'Normalization':
        return 'TR', f'Chu kỳ {c.cycle_code} của {c.org_code} chưa sang giai đoạn chuẩn hóa ({c.status})'
    return None


def publish_block(db: Session, c: AppraisalCycle) -> tuple[str, str, list[str]] | None:
    parts = P.split(db, c)
    waiting = [gs.emp_code for gs, _ in parts['waiting']]
    if waiting:
        return 'BR-44.5', f'Còn {len(waiting)} người chờ L1 đánh giá (L1 còn hạn tới hạn đánh giá tối đa)', waiting
    pending = [gs.emp_code for gs, _ in parts['members'] if gs.status == 'Pre-Normalized']
    if pending:
        return 'DR-25', f'Còn {len(pending)} người chưa có mức chuẩn hóa: áp mức (có lý do) rồi mới publish', pending
    return None


def _publish(db: Session, actor: Actor, g: Granted, c: AppraisalCycle):
    blocked = _open(db, actor, g, c)
    if blocked:
        return blocked
    b = publish_block(db, c)
    return (b[0], b[1]) if b else None


APPLY_POOL = Action('apply_pool', 'PM-33', 'X', _open)
APPLY_PERSON = Action('apply_person', 'PM-33', 'X', _open)
PUBLISH = Action('publish', 'PM-34', 'X', _publish)
ALL = [APPLY_POOL, APPLY_PERSON, PUBLISH]
