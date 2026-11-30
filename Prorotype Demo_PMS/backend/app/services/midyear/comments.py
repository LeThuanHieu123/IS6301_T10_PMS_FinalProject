"""Comment Mid-Year (BR-16, docx 4.7, 4.8; brief INC-06 AC-4): on one KPI or for the whole goal sheet (kpi_code
empty), between the employee, the person rating, Campus HR and Corporate HR within their scope (PM-20). No Yes / No,
no limit of turns, the status never changes (BR-16.2). Written while the cycle is in stage Mid-Year; read only from
Year-End (BR-16.4, window.comment_block). No edit, no delete (the talk stays as it was, brief INC-06).

Who is told (MY_COMMENT_NEW, decision 0026 B2 "người trong cuộc"): the employee and the person rating now always; a
Campus HR / Corporate HR only after he has commented on this goal sheet himself; never the writer.

A reply (BR-16.5) is a comment too: same rights, window, length and notification, and it takes the KPI of the comment it
answers. A comment has up to three tiers of replies (CR-026): a reply to a tier-3 reply stays on tier 3 under the same parent
and keeps reply_to_id (whom it answers). Files with a comment: comment_files.py (BR-16.7). Reactions: reactions.py."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, clock
from app.core.context import Actor
from app.core.errors import NotFound, RuleError
from app.data.feedback_tables import Feedback
from app.data.goal_tables import GoalSheet
from app.services.goal import build
from app.services.midyear import comment_files, my_actions, rater
from app.services.notify.send import notify
from app.services.org.people import display_name

PHASE = 'MY'
MAX_LEN = 1000
MAX_DEPTH = 3                                  # tiers of replies under a comment (BR-16.5)
HR_ROLES = ('Campus HR', 'Corporate HR')


def of_sheet(db: Session, gs: GoalSheet) -> list[Feedback]:
    q = (select(Feedback).where(Feedback.goal_sheet_id == gs.goal_sheet_id, Feedback.phase == PHASE)
         .order_by(Feedback.created_at, Feedback.feedback_id))
    return list(db.scalars(q))


def get(db: Session, feedback_id: int) -> Feedback:
    """A comment or a reply (never a nhận xét of a rating, which is a Feedback of another phase)."""
    f = db.get(Feedback, feedback_id)
    if f is None or f.phase != PHASE:
        raise NotFound(f'Không có comment {feedback_id}')
    return f


def depth_of(db: Session, f: Feedback) -> int:
    """0 for a comment, 1 for its reply, … up to MAX_DEPTH, counted along parent_id."""
    depth = 0
    while f.parent_id is not None and depth < MAX_DEPTH:
        f, depth = db.get(Feedback, f.parent_id), depth + 1
    return depth


def _place(db: Session, gs: GoalSheet, answered_id: int) -> tuple[Feedback, int, int]:
    """Where a reply to comment `answered_id` goes: (the comment answered, its parent_id, its reply_to_id). A reply to a
    tier-3 reply is a sibling of it (same parent), so the talk never goes deeper than MAX_DEPTH."""
    answered = get(db, answered_id)
    if answered.goal_sheet_id != gs.goal_sheet_id:
        raise RuleError('VALIDATION', 'Câu trả lời phải ở cùng goal sheet với comment gốc', {'parent_id': 'Comment gốc ở goal sheet khác'})
    parent = answered.parent_id if depth_of(db, answered) >= MAX_DEPTH else answered.feedback_id
    return answered, parent, answered.feedback_id


def add(db: Session, actor: Actor, gs: GoalSheet, kpi_code: str | None, content: str, parent_id: int | None = None,
        files: list[comment_files.Upload] | None = None) -> Feedback:
    """A comment (parent_id empty) or a reply to comment `parent_id`, with its files (BR-16.7): nothing is stored when
    anything is wrong, files included."""
    g = actions.ensure(db, actor, my_actions.COMMENT, gs, my_actions.relations(db, actor, gs))
    text = (content or '').strip()
    checked = comment_files.check(files or [])
    if not text and not checked:
        raise RuleError('VALIDATION', 'Nhập nội dung comment hoặc đính kèm ít nhất 1 file', {'content': 'Nhập nội dung comment hoặc đính kèm file'})
    if len(text) > MAX_LEN:
        raise RuleError('VALIDATION', f'Comment tối đa {MAX_LEN} chữ', {'content': f'Tối đa {MAX_LEN} chữ'})
    answered, parent, reply_to = _place(db, gs, parent_id) if parent_id is not None else (None, None, None)
    if answered is not None:
        kpi_code = answered.kpi_code
    elif kpi_code and kpi_code not in {x.kpi_code for x in build.lines(db, gs)}:
        raise RuleError('VALIDATION', f'{gs.goal_sheet_id} không có KPI {kpi_code}')
    acting = rater.acting_for(db, gs, actor.emp_code) if g.role == 'L1' else None
    row = Feedback(goal_sheet_id=gs.goal_sheet_id, kpi_code=kpi_code or None, phase=PHASE, from_emp_code=actor.emp_code,
                   from_role=my_actions.ROLE_NAME[g.role], on_behalf_of=acting, content=text, created_at=clock.now(db),
                   parent_id=parent, reply_to_id=reply_to)
    db.add(row)
    db.flush()
    comment_files.save(db, actor, row, checked)
    _tell(db, gs, row)
    return row


def participants(db: Session, gs: GoalSheet) -> list[str]:
    """Employee, the person rating now, and every HR who has commented on this goal sheet (decision 0026 B2)."""
    who, _ = rater.rater_of(db, gs)
    hr = [f.from_emp_code for f in of_sheet(db, gs) if f.from_role in HR_ROLES]
    return list(dict.fromkeys([gs.emp_code, *([who] if who else []), *hr]))


def _tell(db: Session, gs: GoalSheet, row: Feedback) -> None:
    to = [p for p in participants(db, gs) if p != row.from_emp_code]
    for emp in to:
        link = (f'/my-review?cycle={gs.cycle_code}' if emp == gs.emp_code else
                f'/team-review/{gs.goal_sheet_id}' if emp == rater.rater_of(db, gs)[0] else
                f'/goal-setting/{gs.goal_sheet_id}?tab=mid-year')
        notify(db, 'MY_COMMENT_NEW', [emp], {'người viết': display_name(db, row.from_emp_code),
                                             'nhân viên': display_name(db, gs.emp_code)}, link)
