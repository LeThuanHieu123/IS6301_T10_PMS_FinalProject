"""Bản lưu cài đặt chuẩn hóa of the cycle of one campus (BR-27.3; CR-034, decision 0036 B4, C2): publish keeps the settings
in force (guideline of each level: standard share and mức lệch cho phép; minimum people of a campus) in the same
transaction. A published cycle (Published / Closed) always reads them from its snapshot: the board (bell curve, level
cards, mean, suggested level) and the tab Cài đặt chuẩn hóa, which is then read only. Editing the settings afterwards only
reaches the campuses not published yet. A published cycle without a snapshot (older data) reads the settings in force."""
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core import clock
from app.core.context import Actor
from app.data.config_tables import AppraisalCycle
from app.data.norm_tables import NormalizationSettingSnapshot
from app.services.normalization import settings

PUBLISHED = ('Published', 'Closed')


def kept(db: Session, c: AppraisalCycle | None) -> NormalizationSettingSnapshot | None:
    """The snapshot a published cycle reads; None for a cycle not published (it reads the settings in force)."""
    if c is None or c.status not in PUBLISHED:
        return None
    return db.get(NormalizationSettingSnapshot, c.id)


def keep(db: Session, actor: Actor, c: AppraisalCycle) -> NormalizationSettingSnapshot:
    """Publish: write (or rewrite) the snapshot of the settings in force for this cycle."""
    g = settings.guideline(db)
    row = db.get(NormalizationSettingSnapshot, c.id) or NormalizationSettingSnapshot(cycle_id=c.id)
    row.guideline = [{'level_code': x['level_code'], 'standard_share': f"{Decimal(x['standard_share']):f}",
                      'tolerance': f"{Decimal(x['tolerance']):f}"} for x in g]
    row.min_pool_size = settings.min_pool_size(db)
    row.saved_at, row.saved_by = clock.now(db), actor.emp_code
    db.add(row)
    db.flush()
    return row


def guideline(db: Session, c: AppraisalCycle | None) -> list[dict]:
    """[{level_code, standard_share, tolerance}] (Decimal) of the cycle: its snapshot once published, else in force."""
    row = kept(db, c)
    return settings.guideline(db) if row is None else settings.from_kept(row.guideline)


def min_pool_size(db: Session, c: AppraisalCycle | None) -> int:
    row = kept(db, c)
    return settings.min_pool_size(db) if row is None else row.min_pool_size
