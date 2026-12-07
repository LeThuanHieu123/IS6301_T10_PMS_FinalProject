"""Settings of menu 4 (PM-36; BR-25.2, BR-27.1, BR-23.1, BR-27.3): the guideline distribution (standard share and tolerance =
mức lệch cho phép of each rating level, stored as fractions, typed as percents), the minimum people of a pool (default 5)
and the level catalog (fixed −15% … +15%, shown only). Who / when last saved comes from the audit log (no stamp columns in
the spec). A published cycle shows the snapshot kept at its publish instead (snapshot.py, CR-034)."""
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import audit
from app.core.context import Actor
from app.core.errors import RuleError
from app.data.norm_tables import GuidelineDistribution, NormalizationLevel, NormalizationSetting
from app.data.system_tables import AuditLog
from app.services.normalization.calc import ORDER, ideal_mean
from app.services.org.people import display_name
from app.services.rating.score import POINTS

ENTITY, KEY = 'Normalization Setting', 'settings'


def guideline(db: Session) -> list[dict]:
    rows = {g.level_code: g for g in db.scalars(select(GuidelineDistribution))}
    return [{'level_code': c, 'standard_share': rows[c].standard_share, 'tolerance': rows[c].tolerance} for c in ORDER]


def from_kept(rows: list[dict]) -> list[dict]:
    """The guideline kept in a snapshot (fraction strings) as Decimals, in the order 1A … 5B."""
    by = {x['level_code']: x for x in rows}
    return [{'level_code': c, 'standard_share': Decimal(by[c]['standard_share']), 'tolerance': Decimal(by[c]['tolerance'])}
            for c in ORDER]


def min_pool_size(db: Session) -> int:
    s = db.get(NormalizationSetting, 1)
    return s.min_pool_size if s else 5


def levels(db: Session) -> list[NormalizationLevel]:
    return list(db.scalars(select(NormalizationLevel).order_by(NormalizationLevel.sort)))


def level(db: Session, code: str | None) -> NormalizationLevel:
    row = db.get(NormalizationLevel, code) if code else None
    if row is None:
        raise RuleError('BR-23.1', 'Mức chuẩn hóa phải là một mức trong danh mục −15% … +15%',
                        {'level_code': 'Chọn một mức trong danh mục'})
    return row


def by_pct(db: Session, pct: Decimal | None) -> NormalizationLevel | None:
    return None if pct is None else db.scalar(select(NormalizationLevel).where(NormalizationLevel.pct == pct))


def no_change(db: Session) -> NormalizationLevel:
    """The level of 0% in the catalog (No Change, NL-000): what publish gives people still without a level (CR-033)."""
    row = by_pct(db, Decimal(0))
    if row is None:
        raise RuleError('BR-23.1', 'Danh mục mức chuẩn hóa thiếu mức No Change 0%')
    return row


def view(db: Session, kept=None) -> dict:
    """The settings in force, or `kept` = the snapshot of a published cycle (BR-27.3, snapshot.py): then the guideline and the
    minimum are the ones kept at publish and "last saved" is that moment (`snapshot_at`)."""
    if kept is not None:
        g = from_kept(kept.guideline)
        minimum, who, at = kept.min_pool_size, display_name(db, kept.saved_by), kept.saved_at.isoformat()
    else:
        g = guideline(db)
        last = db.scalar(select(AuditLog).where(AuditLog.entity == ENTITY).order_by(AuditLog.id.desc()).limit(1))
        minimum = min_pool_size(db)
        who = display_name(db, last.actor_emp) if last and last.actor_emp else None
        at = last.biz_at.isoformat() if last else None
    return {'guideline': [{'level_code': x['level_code'], 'points': POINTS[x['level_code']],
                           'standard_share': f"{x['standard_share']:f}", 'tolerance': f"{x['tolerance']:f}"} for x in g],
            'ideal_mean': f'{ideal_mean(g).quantize(Decimal("0.000001")):f}', 'min_pool_size': minimum,
            'levels': [{'level_code': x.level_code, 'name': x.name, 'pct': f'{x.pct:f}'} for x in levels(db)],
            'updated_by': who, 'updated_at': at, 'snapshot_at': at if kept is not None else None}


def save(db: Session, actor: Actor, rows: list[dict], min_size: int | None) -> dict:
    """BR-27.1: shares 0 … 1 adding up to 1, tolerances ≥ 0; BR-25.2: minimum ≥ 1 (review G4.8 lượt 0 F9)."""
    fields: dict[str, str] = {}
    by = {r['level_code']: r for r in rows}
    if set(by) != set(ORDER):
        raise RuleError('BR-27.1', 'Guideline phải có đủ 10 mức 1A … 5B')
    for code in ORDER:
        share, tol = Decimal(str(by[code]['standard_share'])), Decimal(str(by[code]['tolerance']))
        if not Decimal(0) <= share <= Decimal(1):
            fields[f'{code}.standard_share'] = 'Tỷ lệ chuẩn từ 0% tới 100%'
        if tol < 0 or tol > 1:
            fields[f'{code}.tolerance'] = 'Mức lệch cho phép từ 0% tới 100%'
        for key, v in (('standard_share', share), ('tolerance', tol)):     # column Numeric(5,4): 2 decimals of a percent
            if v != v.quantize(Decimal('0.0001')):
                fields[f'{code}.{key}'] = 'Tối đa 2 chữ số thập phân ở % (ví dụ 12.35%)'
    total = sum(Decimal(str(by[c]['standard_share'])) for c in ORDER)
    if total != Decimal(1):
        fields['total'] = f'Tổng tỷ lệ chuẩn phải là 100% (đang là {total * 100:g}%)'
    if min_size is None or min_size < 1:
        fields['min_pool_size'] = 'Số nhân viên tối thiểu là số nguyên từ 1'
    if fields:
        raise RuleError('BR-27.1', 'Cài đặt chưa hợp lệ', fields)
    for code in ORDER:
        g = db.get(GuidelineDistribution, code)
        g.standard_share = Decimal(str(by[code]['standard_share']))
        g.tolerance = Decimal(str(by[code]['tolerance']))
    s = db.get(NormalizationSetting, 1)
    s.min_pool_size = min_size
    audit.log(db, entity=ENTITY, key=KEY, event='save_settings', actor=actor, actor_role='CHR')
    db.flush()
    return view(db)
