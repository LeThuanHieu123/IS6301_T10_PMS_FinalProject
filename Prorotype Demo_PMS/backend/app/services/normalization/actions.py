"""Buttons of menu 4, one Action each (core/actions.py); only Corporate HR holds the rows (PM-33 X, PM-34 X, PM-36 U):
- apply_pool / apply_person (PM-33): the cycle of the campus is in Normalization (after publish the board is read-only);
- open_publish (PM-34): the button Publish opens its confirm box while the cycle of the campus is in Normalization
  (CR-033, decision 0035 B5): the box tells what publish will do, or why it cannot be done yet;
- publish (PM-34, BR-44.5): nobody of the campus still waits for the L1 (YE Self-Rated / YE Self-Missing / YE
  Manager-Rated of an Active employee: the L1 may still submit until the latest date). That is the only block: people
  still without a level (Pre-Normalized, DR-25) get No Change 0% with the reason Corporate HR types in the confirm box,
  in the same command (publish.py, BR-24.2). A campus with nobody in it may be published (review G4.8 lượt 0 F8); there
  is no date block (Q-01)."""
from sqlalchemy.orm import Session

from app.core.actions import Action
from app.core.context import Actor
from app.core.permissions import Granted
from app.data.config_tables import AppraisalCycle
from app.services.normalization import pool as P


def _open(db: Session, actor: Actor, g: Granted, c: AppraisalCycle):
    if c.status in ('Published', 'Closed'):
        return 'BR-24.1', f'Campus {c.org_code} đã publish: không chuẩn hóa lại được'
    if c.status != 'Normalization':
        return 'TR', f'Chu kỳ {c.cycle_code} của campus {c.org_code} chưa sang giai đoạn chuẩn hóa ({c.status})'
    return None


def publish_block(db: Session, c: AppraisalCycle) -> tuple[str, str] | None:
    """BR-44.5: people still waiting for the L1 within the latest date; counted, never listed (decision 0035 A8)."""
    waiting = len(P.split(db, c)['waiting'])
    if waiting:
        return 'BR-44.5', f'Còn {waiting} người chờ L1 đánh giá (L1 còn hạn tới hạn đánh giá tối đa)'
    return None


def _publish(db: Session, actor: Actor, g: Granted, c: AppraisalCycle):
    return _open(db, actor, g, c) or publish_block(db, c)


APPLY_POOL = Action('apply_pool', 'PM-33', 'X', _open)
APPLY_PERSON = Action('apply_person', 'PM-33', 'X', _open)
OPEN_PUBLISH = Action('open_publish', 'PM-34', 'X', _open)
PUBLISH = Action('publish', 'PM-34', 'X', _publish)
ALL = [APPLY_POOL, APPLY_PERSON, OPEN_PUBLISH, PUBLISH]
SAVE_SETTINGS = Action('save_settings', 'PM-36', 'U')      # button Sửa of the tab Cài đặt chuẩn hóa (CR-033 B7)
