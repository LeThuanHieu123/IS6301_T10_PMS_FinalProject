"""Seed layer L6 (INC-8, brief INC-08 "INC-8" mục Dữ liệu):
- reference rows of sheet Normalization: the 7 levels NL-M15 … NL-P15 (rows 5 - 11), the guideline of the 10 rating
  levels (rows 16 - 25: standard share, tolerance), the Settings row (minimum people of a pool = 5, BR-25.2);
- the normalization of cycle 2025 (already Closed in the xlsx): each pool gets its suggested level (No Change under the
  minimum) with the reason "Theo mức gợi ý của campus", by Corporate HR EMP-004 on 10/12/2025, then is published on
  12/12/2025: 43 goal sheets Published with norm_pct / final_score / final_level, records Confirmed, and the settings
  kept for each published cycle (default settings, BR-27.3; CR-034, decision 0036 C2). Written directly
  with History rows of those dates (the cycle is Closed, so the screens' commands cannot run), with the same arithmetic
  as the board (services/normalization/calc.py)."""
import datetime as dt
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.norm_tables import (
    GuidelineDistribution,
    NormalizationLevel,
    NormalizationRecord,
    NormalizationSetting,
    NormalizationSettingSnapshot,
)
from app.data.seed.loader import rows
from app.data.system_tables import AuditLog
from app.services.normalization import calc

TZ = ZoneInfo('Asia/Ho_Chi_Minh')
YEAR = 2025
CHR = 'EMP-004'
APPLIED_AT = dt.datetime(2025, 12, 10, 10, 0, tzinfo=TZ)
PUBLISHED_AT = dt.datetime(2025, 12, 12, 16, 0, tzinfo=TZ)
REASON = 'Theo mức gợi ý của campus'
EXPECTED_L6 = {'normalization_level': 7, 'guideline_distribution': 10, 'published_2025': 43, 'setting_snapshot': 5}


def _reference(db: Session) -> None:
    for i, c in enumerate(rows('Normalization', r'NL-(M|P)?\d+')):
        db.add(NormalizationLevel(level_code=c[0], name=c[1], pct=Decimal(c[2]), sort=i + 1))
    for c in rows('Normalization', r'[1-5][AB]'):
        db.add(GuidelineDistribution(level_code=c[0], standard_share=Decimal(c[2]), tolerance=Decimal(c[3])))
    db.add(NormalizationSetting(id=1, min_pool_size=5))
    db.flush()


def _audit(db: Session, entity: str, key: str, event: str, before: str | None, after: str, emp: str | None, role: str,
           at: dt.datetime, reason: str | None = None) -> None:
    db.add(AuditLog(entity=entity, entity_key=key, event=event, from_status=before, to_status=after, actor_emp=emp,
                    actor_role=role, reason=reason, biz_date=at.date(), biz_at=at, real_at=dt.datetime.now(TZ)))


def _publish_2025(db: Session) -> None:
    guide = [{'level_code': g.level_code, 'standard_share': g.standard_share, 'tolerance': g.tolerance}
             for g in db.scalars(select(GuidelineDistribution))]
    ideal = calc.ideal_mean(guide)
    cycles = db.scalars(select(AppraisalCycle).where(AppraisalCycle.appraisal_year == YEAR).order_by(AppraisalCycle.org_code))
    for c in cycles:
        sheets = list(db.scalars(select(GoalSheet).where(GoalSheet.cycle_id == c.id, GoalSheet.status == 'Pre-Normalized')))
        if not sheets:
            continue
        pct = calc.suggest([gs.pre_norm_score for gs in sheets], ideal, 5) or Decimal(0)
        code = calc.level_code_of(pct)
        rec = NormalizationRecord(cycle_id=c.id, cycle_code=c.cycle_code, scope_type='Pool', pool_or_emp=c.org_code,
                                  level_code=code, suggested_level=code, reason=REASON, round_no=1, applied_by=CHR,
                                  status='Confirmed')
        db.add(rec)
        db.add(NormalizationSettingSnapshot(cycle_id=c.id, min_pool_size=5, saved_at=PUBLISHED_AT, saved_by=CHR, guideline=[
            {'level_code': g['level_code'], 'standard_share': f"{g['standard_share']:f}", 'tolerance': f"{g['tolerance']:f}"}
            for g in guide]))
        key = f'{c.id}/Pool/{c.org_code}'
        name = db.get(NormalizationLevel, code).name
        _audit(db, 'Normalization Record', key, 'choose_level', None, 'Draft', CHR, 'CHR', APPLIED_AT,
               f'Vòng 1 · {code} {name} ({pct * 100:+.0f}%): {REASON}')
        _audit(db, 'Normalization Record', key, 'recalculate_rating_score', 'Draft', 'Applied', None, 'SYS', APPLIED_AT)
        _audit(db, 'Normalization Record', key, 'publish_pool', 'Applied', 'Confirmed', None, 'SYS', PUBLISHED_AT)
        for gs in sheets:
            gs.norm_pct, gs.final_score = pct, calc.post_norm(gs.pre_norm_score, pct)
            gs.final_level, gs.published_date = calc.final_level(gs.final_score), PUBLISHED_AT.date()
            _audit(db, 'Goal Sheet', gs.goal_sheet_id, 'recalculate_rating_score', 'Pre-Normalized', 'Normalized', None, 'SYS',
                   APPLIED_AT)
            _audit(db, 'Goal Sheet', gs.goal_sheet_id, 'publish_pool', 'Normalized', 'Published', CHR, 'CHR', PUBLISHED_AT)
            gs.status, gs.updated_by, gs.updated_at = 'Published', CHR, PUBLISHED_AT
    db.flush()


def seed_l6(db: Session) -> dict[str, int]:
    _reference(db)
    _publish_2025(db)
    count = lambda m: db.scalar(select(func.count()).select_from(m))          # noqa: E731
    published = db.scalar(select(func.count()).select_from(GoalSheet).join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id)
                          .where(AppraisalCycle.appraisal_year == YEAR, GoalSheet.status == 'Published'))
    return {'normalization_level': count(NormalizationLevel), 'guideline_distribution': count(GuidelineDistribution),
            'published_2025': published, 'setting_snapshot': count(NormalizationSettingSnapshot)}
