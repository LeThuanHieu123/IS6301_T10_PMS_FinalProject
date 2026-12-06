"""Tab Tổng kết of Mid-Year (BR-47, decision 0027 B7; CR-025): five boxes of free text for each side, saved apart from the
rating of the KPIs.

- Who: the employee while his self rating is a draft (PM-18 U), the L1 or the person acting for him while his rating is a
  draft (PM-28 U, a backup also PM-27 X). The same actions, windows and 31/07 lock as the rating of the KPIs (save_self /
  save_l1), so there is no new button to guard.
- Boxes: Thành tích nổi bật, Điểm mạnh, Khó khăn gặp phải, Cần cải thiện, Kế hoạch nửa cuối năm; plain text, up to 1.000
  letters each. A draft may be saved with empty boxes; the Submit of a side needs all five (BR-47.1 from docx / xlsx bản 24;
  BA lead 03/12/2026, decision 0031 B2, E1; CR-028), see `gaps`. Year-End (INC-7) reuses the rows with phase YE (`side.phase`)
  and the same Submit rule (BR-47.5, decision 0031 E4; CR-030); its 5th box is Kế hoạch năm tới.
- A save is checked against the revision of the goal sheet and adds one (DR-05); a refused save changes nothing.
- Who sees a side = who sees the rating of that side (core/visibility.py, BR-47.3); the files of the tab are the files of the
  side with no KPI (attachments.py, BR-47.2)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, clock
from app.core.context import Actor
from app.core.errors import RuleError
from app.data.feedback_tables import ReviewSummary
from app.data.goal_tables import GoalSheet
from app.services.goal.submit import check_revision
from app.services.midyear import my_actions, rater
from app.services.midyear.sides import Side
from app.services.midyear.view_parts import at
from app.services.org.people import display_name

PHASE = 'MY'
BOXES = ('achievements', 'strengths', 'challenges', 'improvements', 'action_plan')
LABELS = {'achievements': 'Thành tích nổi bật', 'strengths': 'Điểm mạnh', 'challenges': 'Khó khăn gặp phải',
          'improvements': 'Cần cải thiện', 'action_plan': 'Kế hoạch nửa cuối năm'}
LABELS_YE = {**LABELS, 'action_plan': 'Kế hoạch năm tới'}                  # BR-47.5
MAX_LEN = 1000


def row_of(db: Session, gs: GoalSheet, side: str, phase: str = PHASE) -> ReviewSummary | None:
    return db.scalar(select(ReviewSummary).where(ReviewSummary.goal_sheet_id == gs.goal_sheet_id,
                                                 ReviewSummary.phase == phase, ReviewSummary.side == side))


def save(db: Session, actor: Actor, gs: GoalSheet, side: Side, rev: int | None, boxes: dict[str, str | None]) -> None:
    check_revision(gs, rev)
    actions.ensure(db, actor, side.save, gs, my_actions.relations(db, actor, gs))
    text = {k: (boxes.get(k) or '').strip() for k in BOXES}
    errors = {k: 'Tối đa 1.000 chữ' for k, v in text.items() if len(v) > MAX_LEN}
    if errors:
        raise RuleError('VALIDATION', 'Có nhận xét tổng kết quá 1.000 chữ: rút gọn các nhận xét báo đỏ', errors)
    acting = rater.acting_for(db, gs, actor.emp_code) if side.name == 'L1' else None
    row = row_of(db, gs, side.name, side.phase)
    now = clock.now(db)                                   # before a new row exists (clock reads the DB)
    if row is None:
        row = ReviewSummary(goal_sheet_id=gs.goal_sheet_id, phase=side.phase, side=side.name, saved_by=actor.emp_code)
        db.add(row)
    for k, v in text.items():
        setattr(row, k, v)
    row.saved_by, row.on_behalf_of, row.saved_at = actor.emp_code, acting, now
    gs.revision += 1
    db.flush()


def gaps(db: Session, gs: GoalSheet, side: str, phase: str = PHASE) -> dict[str, str]:
    """The boxes of this side still empty, as {'summary.<box>': message}: the Submit of the side is refused while any is
    (decision 0031 B2; Year-End BR-47.5). Text made of spaces only counts as empty."""
    row = row_of(db, gs, side, phase)
    names = LABELS_YE if phase == 'YE' else LABELS
    return {f'summary.{k}': f'Nhập "{names[k]}" trước khi Submit' for k in BOXES if not (row and (getattr(row, k) or '').strip())}


def side_view(db: Session, gs: GoalSheet, side: str, files: list[dict], phase: str = PHASE) -> dict:
    """One side as the page shows it: the five boxes (empty text when nothing was saved), who saved them and the files."""
    row = row_of(db, gs, side, phase)
    return {**{k: getattr(row, k) if row else '' for k in BOXES}, 'files': files,
            'saved_by': display_name(db, row.saved_by) if row else None,
            'on_behalf_of': display_name(db, row.on_behalf_of) if row and row.on_behalf_of else None,
            'saved_at': at(row.saved_at) if row else None}
