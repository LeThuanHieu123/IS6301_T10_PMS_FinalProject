"""The result after publish in the Year-End block of menus 6, 5 and 3 (PM-35; BR-28.2, BR-36.5, BR-36.8, BR-44.6, VIS-8;
brief INC-08 "INC-8" bảng "Ai thấy gì", màn hình 2 - 3). Before publish nobody gets it here (Corporate HR works on the
board, BR-36.3); after publish:
- the employee: final rating (a level), self total, L1 total, and the note "đã điều chỉnh khi chuẩn hóa" when the final
  rating differs from the level of his self and L1 totals with the weights of the policy (= pre_norm_level, BR-36.8); never
  the score before normalization nor the percent (Q-04);
- the L1, Campus HR, Corporate HR: the same plus the level applied and the score after normalization (review G4.8 lượt 0 Q3);
- a goal sheet left YE Manager-Missing of a published pool: "Chưa có kết quả: thiếu L1 rating" (BR-44.6)."""
from decimal import Decimal

from sqlalchemy.orm import Session

from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet

MISSING_TEXT = 'Chưa có kết quả: thiếu L1 rating'
ADJUSTED_TEXT = 'Đã điều chỉnh khi chuẩn hóa'


def _f(v: Decimal | None) -> float | None:
    return None if v is None else float(v)


def final(db: Session, kind: str, gs: GoalSheet) -> dict | None:
    c = db.get(AppraisalCycle, gs.cycle_id)
    published_pool = c.status in ('Published', 'Closed')
    if gs.status == 'YE Manager-Missing' and published_pool:
        return {'missing': True, 'message': MISSING_TEXT, 'level': None, 'self_total': None, 'l1_total': None,
                'adjusted': False, 'note': None, 'pct': None, 'score': None, 'published_date': None}
    if gs.status != 'Published':
        return None
    adjusted = gs.final_level != gs.pre_norm_level
    staff = kind != 'EMP'
    return {'missing': False, 'message': None, 'level': gs.final_level, 'self_total': _f(gs.ye_self_score),
            'l1_total': _f(gs.ye_l1_score), 'adjusted': adjusted, 'note': ADJUSTED_TEXT if adjusted and not staff else None,
            'pct': _f(gs.norm_pct) if staff else None, 'score': _f(gs.final_score) if staff else None,
            'published_date': gs.published_date.isoformat() if gs.published_date else None}
