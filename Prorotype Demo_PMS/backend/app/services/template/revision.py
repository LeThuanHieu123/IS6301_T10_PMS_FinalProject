"""DR-05: two people edit the same bản. Every save of a template (information and KRA - KPI, rubric, publish, revoke)
raises its revision; a write that carries an older revision is refused and the screen asks to reload.
Example: Corporate HR A and B open TPL-01 at revision 3; A saves (revision 4); B saves with 3 and is refused."""
from app.core.errors import RuleError
from app.data.template_tables import Template


def check(t: Template, revision: int | None) -> None:
    if revision != t.revision:
        raise RuleError('DR-05', f'{t.template_code} vừa được tài khoản khác lưu (bản lưu thứ {t.revision}, bạn đang xem bản thứ '
                                 f'{revision}). Tải lại trang để xem bản mới rồi làm lại (DR-05).')


def bump(t: Template) -> None:
    t.revision += 1
