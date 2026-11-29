"""Pieces of the Mid-Year block as the API shows them (view.py): one side of a KPI, a file, a comment."""
from sqlalchemy.orm import Session

from app.core import clock
from app.data.feedback_tables import Feedback, KpiAttachment
from app.data.goal_tables import GoalLine
from app.services.midyear.sides import Side
from app.services.org.people import display_name
from app.services.rating import progress


def num(v):
    return None if v is None else float(v)


def at(v) -> str | None:
    return None if v is None else v.astimezone(clock.TZ).isoformat(timespec='minutes')


def file_view(db: Session, f: KpiAttachment, can_remove: bool) -> dict:
    return {'id': f.attachment_id, 'name': f.file_name, 'type': f.file_type, 'size': f.file_size,
            'by': display_name(db, f.uploaded_by), 'at': at(f.uploaded_at), 'can_remove': can_remove}


def side_view(db: Session, line: GoalLine, side: Side, note: Feedback | None, files: list[dict]) -> dict:
    ach = getattr(line, side.ach)
    ev = progress.evaluate(line, 'MY', ach)
    return {'achievement': num(ach), 'progress': ev['progress'], 'suggested': ev['suggested'], 'milestone': ev['milestone'],
            'fill': ev['fill'], 'level': getattr(line, side.level), 'note': note.content if note else None,
            'edited': getattr(line, side.edited) == 'Y', 'files': files}


def comment_view(db: Session, f: Feedback, me: str | None) -> dict:
    return {'id': f.feedback_id, 'kpi_code': f.kpi_code, 'author': display_name(db, f.from_emp_code), 'emp_code': f.from_emp_code,
            'role': f.from_role, 'acting_for': display_name(db, f.on_behalf_of) if f.on_behalf_of else None,
            'at': at(f.created_at), 'content': f.content, 'mine': f.from_emp_code == me}


def bar(self_side: dict | None, l1_side: dict | None) -> dict | None:
    """BR-17.4: the bar follows the L1 box when the viewer may see it and it has a number, else the employee box."""
    for src, side in (('l1', l1_side), ('self', self_side)):
        if side is not None and side['achievement'] is not None:
            return {'source': src, 'progress': side['progress'], 'fill': side['fill'], 'milestone': side['milestone']}
    return None
