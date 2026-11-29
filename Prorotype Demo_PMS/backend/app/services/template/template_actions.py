"""Buttons of a template bản gốc (menu 2.2 for Corporate HR): one Action per button, guarded by the rule that can block
it now. Rights (Role_Permission): PM-05 create / edit Draft / publish (C R U A), PM-06 revoke, edit while Revoked,
publish again, delete (X), PM-08 rubric (U). Campus HR holds only R, so he gets no button."""
from sqlalchemy.orm import Session

from app.core.actions import Action
from app.core.context import Actor
from app.core.permissions import Granted, grants
from app.data.template_tables import Template
from app.services.template import content, weights
from app.services.template.usage import has_submitted_goal

PUBLISHED_NO_EDIT = 'Template Published không sửa trực tiếp: bấm Revoke trước rồi mới sửa (BR-38.2)'


def _revoked_right(actor: Actor) -> tuple[str, str] | None:
    """Editing / publishing a Revoked template is PM-06 X (sửa khi Revoked, publish lại)."""
    return None if grants(actor, 'PM-06', 'X') else ('PM-06', 'Không có quyền sửa / publish lại template Revoked')


def _edit_guard(db: Session, actor: Actor, g: Granted, t: Template):
    if t.status == 'Published':
        return 'BR-38.2', PUBLISHED_NO_EDIT
    return _revoked_right(actor) if t.status == 'Revoked' else None


def _rubric_guard(db: Session, actor: Actor, g: Granted, t: Template):
    if t.status == 'Published':
        return 'BR-06.1', 'Rubric sửa trên template Draft hoặc Revoked: bấm Revoke trước (BR-06.1, BR-38.2)'
    return _revoked_right(actor) if t.status == 'Revoked' else None


def _publish_guard(db: Session, actor: Actor, g: Granted, t: Template):
    if t.status == 'Published':
        return 'TR', 'Template đang Published'
    if t.status == 'Revoked' and (no := _revoked_right(actor)):
        return no
    c = content.build(db, t)
    problems = weights.publish_problems(c)
    return (problems[0][0], 'Chưa publish được: ' + '; '.join(m for _, m in problems)) if problems else None


def _revoke_guard(db: Session, actor: Actor, g: Granted, t: Template):
    return None if t.status == 'Published' else ('TR', f'Template đang {t.status}: chỉ template Published mới Revoke được')


def _delete_guard(db: Session, actor: Actor, g: Granted, t: Template):
    if t.status == 'Published':
        return 'BR-38.7', 'Template Published không xóa được: Revoke trước (BR-38.7)'
    if t.status == 'Revoked' and has_submitted_goal(db, t.template_code):
        return 'BR-38.7', 'Đã có nhân viên Submit goal giao từ template này: chỉ giữ Revoked hoặc publish lại (BR-38.7)'
    if t.status == 'Draft' and has_submitted_goal(db, t.template_code):
        # seed data only: before S-TPL2026 the 8 templates are Draft and the 2025 goal sheets were given from them
        return 'BR-38.8', 'Template đã có goal sheet được Submit (dữ liệu 2025): không xóa được, chỉ publish (BR-38.8)'
    return None


EDIT = Action('edit', 'PM-05', 'U', _edit_guard)
EDIT_RUBRIC = Action('edit_rubric', 'PM-08', 'U', _rubric_guard)
PUBLISH = Action('publish', 'PM-05', 'A', _publish_guard)
REVOKE = Action('revoke', 'PM-06', 'X', _revoke_guard)
DELETE = Action('delete', 'PM-06', 'X', _delete_guard)
ALL = [EDIT, EDIT_RUBRIC, PUBLISH, REVOKE, DELETE]
