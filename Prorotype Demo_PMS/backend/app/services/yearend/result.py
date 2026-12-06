"""Kết quả Year-End by level (decision 0032 B3, C6; decision 0033 B0, C3; CR-030): the same shape as Kết quả Mid-Year
(services/midyear/result.py, same formula through services/rating/score.py) with the Year-End levels: the level of every KRA
and of the goal sheet for each side and for both, with the Self : L1 weights of the policy fixed into the cycle (BR-33.1).
Who sees a side follows core/visibility.py through view.py; a self side locked at 5B counts as shown (BR-34.2).
- Before publish the level of both sides is the level before normalization (BR-21.1; = pre_norm_level once the L1
  submitted). The employee does not get it: he does not see the L1 side yet (BR-36.1, BR-36.7).
- After publish the level is the final rating after normalization (BR-36.5), for everyone who sees the block; a goal sheet
  of a published pool left without an L1 rating has none (BR-44.6).
Only levels go out, never a score (BR-21.1, BR-36.5)."""
from sqlalchemy.orm import Session

from app.data.goal_tables import GoalLine, GoalSheet
from app.services.midyear import result as shared
from app.services.rating.level_names import name_vn
from app.services.yearend.sides import L1, SELF


def view(db: Session, gs: GoalSheet, lines: list[GoalLine], see_self: bool, see_l1: bool, final: dict | None) -> dict:
    """The part `result` of the Year-End block; `final` is the result after publish (normalization/final_view.py)."""
    r = shared.view(db, gs, lines, see_self, see_l1, (SELF, L1))
    if final is None:                                     # not published yet: the level before normalization
        return r
    level = None if final['missing'] else final['level']
    return {**r, 'level': level, 'label': name_vn(level)}
