"""Pieces of the Mid-Year block as the API shows them (view.py): one side of a KPI, a file, a comment with its replies (up to
three tiers, BR-16.5), its files (BR-16.7) and reactions."""
from sqlalchemy.orm import Session

from app.core import clock
from app.data.feedback_tables import CommentAttachment, CommentReaction, Feedback, KpiAttachment
from app.data.goal_tables import GoalLine
from app.services.midyear.comment_files import is_image
from app.services.midyear.reactions import KINDS
from app.services.midyear.sides import Side
from app.services.org.people import display_name
from app.services.rating import progress
from app.services.template import rubric as trubric
from app.services.template import view as tview
from app.services.template.weights import effective


def num(v):
    return None if v is None else float(v)


def at(v) -> str | None:
    return None if v is None else v.astimezone(clock.TZ).isoformat(timespec='minutes')


def kpi_head(db: Session, x: GoalLine, about: dict[str, str]) -> dict:
    """What a KPI of the rating block shows whatever the side: weights, target, attributes, the rubric of its goal line
    (levels still on, Default / Customized) and its description from the library (Mid-Year and Year-End blocks)."""
    return {'kpi_code': x.kpi_code, 'kpi_name': x.kpi_name, 'weight_in_kra': num(x.weight_in_kra),
            'effective_weight': float(effective(x.kra_weight, x.weight_in_kra)), 'target': num(x.target), 'unit': x.unit,
            'description': about.get(x.kpi_code, ''), 'progress_type': x.progress_type, 'direction': x.direction,
            'cumulative': x.cumulative, 'auto_rating': x.auto_rating,
            'levels': progress.enabled_levels(x.rubric), 'rubric': tview.rubric_levels(db, x.rubric),
            'rubric_status': trubric.status_of_levels(x.rubric)}


def file_view(db: Session, f: KpiAttachment, can_remove: bool) -> dict:
    return {'id': f.attachment_id, 'name': f.file_name, 'type': f.file_type, 'size': f.file_size,
            'by': display_name(db, f.uploaded_by), 'at': at(f.uploaded_at), 'can_remove': can_remove}


def side_view(db: Session, line: GoalLine, side: Side, note: Feedback | None, files: list[dict]) -> dict:
    ach = getattr(line, side.ach)
    ev = progress.evaluate(line, side.phase, ach)
    return {'achievement': num(ach), 'progress': ev['progress'], 'suggested': ev['suggested'], 'milestone': ev['milestone'],
            'fill': ev['fill'], 'level': getattr(line, side.level), 'note': note.content if note else None,
            'edited': getattr(line, side.edited) == 'Y', 'files': files}


def reactions_view(db: Session, rows: list[CommentReaction], me: str | None) -> dict:
    """BR-16.6: how many of each kind (all five, 0 when none), the viewer's own, and who gave what (oldest first)."""
    counts = {k: sum(1 for r in rows if r.reaction == k) for k in KINDS}
    mine = next((r.reaction for r in rows if r.emp_code == me), None)
    return {'counts': counts, 'mine': mine, 'people': [{'name': display_name(db, r.emp_code), 'reaction': r.reaction} for r in rows]}


def comment_file_view(a: CommentAttachment) -> dict:
    return {'id': a.id, 'file_name': a.file_name, 'mime_type': a.mime_type, 'size_bytes': a.size_bytes, 'is_image': is_image(a)}


def comment_view(db: Session, f: Feedback, me: str | None, reactions: list[CommentReaction], files: list[CommentAttachment],
                 depth: int, reply_to_name: str | None) -> dict:
    return {'id': f.feedback_id, 'kpi_code': f.kpi_code, 'author': display_name(db, f.from_emp_code), 'emp_code': f.from_emp_code,
            'role': f.from_role, 'acting_for': display_name(db, f.on_behalf_of) if f.on_behalf_of else None,
            'at': at(f.created_at), 'content': f.content, 'mine': f.from_emp_code == me, 'depth': depth,
            'reply_to_name': reply_to_name, 'attachments': [comment_file_view(a) for a in files],
            'reactions': reactions_view(db, reactions, me)}


def comment_tree(db: Session, talk: list[Feedback], me: str | None, reactions: dict[int, list[CommentReaction]],
                 files: dict[int, list[CommentAttachment]]) -> list[dict]:
    """BR-16.5: root comments in the order written, each with its replies under it (each tier in the order written).
    A reply says whom it answers (reply_to_name) only when that is not the comment it hangs under: a reply to a tier-3 reply."""
    by_id = {f.feedback_id: f for f in talk}
    nodes = {}
    for f in talk:
        to = by_id.get(f.reply_to_id) if f.reply_to_id not in (None, f.parent_id) else None
        nodes[f.feedback_id] = {**comment_view(db, f, me, reactions.get(f.feedback_id, []), files.get(f.feedback_id, []),
                                               0, display_name(db, to.from_emp_code) if to else None), 'replies': []}
    roots = []
    for f in talk:                                          # in the order written, so each tier keeps that order
        (nodes[f.parent_id]['replies'] if f.parent_id in nodes else roots).append(nodes[f.feedback_id])
    stack = [(n, 0) for n in roots]
    while stack:
        node, depth = stack.pop()
        node['depth'] = depth
        stack += [(r, depth + 1) for r in node['replies']]
    return roots


def bar(self_side: dict | None, l1_side: dict | None) -> dict | None:
    """BR-17.4: the bar follows the L1 box when the viewer may see it and it has a number, else the employee box."""
    for src, side in (('l1', l1_side), ('self', self_side)):
        if side is not None and side['achievement'] is not None:
            return {'source': src, 'progress': side['progress'], 'fill': side['fill'], 'milestone': side['milestone']}
    return None
