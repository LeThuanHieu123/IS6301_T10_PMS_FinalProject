"""Cảm xúc trên comment và trả lời Mid-Year (BR-16.6, decision 0027 B8; CR-025).

- Five kinds, in this order: like (Thích), love (Yêu thích), clap (Hoan hô), wow (Wow), sad (Buồn). One reaction per person
  per comment: another kind replaces the first, null takes it back (the page sends null when the kind in use is clicked again).
- Who may react = who may write a comment on that goal sheet (PM-20 C, DR-29), his own comment included; the window is the
  window of a comment (BR-16.4: from 01/10 read only, taking a reaction back is closed too).
- A reaction is not a comment: no notification, no new revision, not counted in the number of comments."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, clock
from app.core.context import Actor
from app.core.errors import RuleError
from app.data.feedback_tables import CommentReaction, Feedback
from app.data.goal_tables import GoalSheet
from app.services.midyear import my_actions

KINDS = ('like', 'love', 'clap', 'wow', 'sad')


def of_sheet(db: Session, gs: GoalSheet) -> dict[int, list[CommentReaction]]:
    """Reactions of every comment of the goal sheet, by comment id, in the order they were given."""
    q = (select(CommentReaction).join(Feedback, Feedback.feedback_id == CommentReaction.feedback_id)
         .where(Feedback.goal_sheet_id == gs.goal_sheet_id).order_by(CommentReaction.reacted_at, CommentReaction.id))
    out: dict[int, list[CommentReaction]] = {}
    for r in db.scalars(q):
        out.setdefault(r.feedback_id, []).append(r)
    return out


def put(db: Session, actor: Actor, gs: GoalSheet, comment: Feedback, kind: str | None) -> None:
    actions.ensure(db, actor, my_actions.COMMENT, gs, my_actions.relations(db, actor, gs))
    if kind is not None and kind not in KINDS:
        raise RuleError('VALIDATION', 'Chọn một trong 5 cảm xúc: Thích, Yêu thích, Hoan hô, Wow, Buồn',
                        {'reaction': 'Cảm xúc không có trong danh sách'})
    row = db.scalar(select(CommentReaction).where(CommentReaction.feedback_id == comment.feedback_id,
                                                  CommentReaction.emp_code == actor.emp_code))
    if kind is None:
        if row is not None:
            db.delete(row)
    elif row is None:
        db.add(CommentReaction(feedback_id=comment.feedback_id, emp_code=actor.emp_code, reaction=kind, reacted_at=clock.now(db)))
    elif row.reaction != kind:
        row.reaction, row.reacted_at = kind, clock.now(db)
    db.flush()
