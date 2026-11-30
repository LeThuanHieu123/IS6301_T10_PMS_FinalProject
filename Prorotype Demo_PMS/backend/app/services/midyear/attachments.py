"""Files on a KPI (BR-46; brief INC-06 AC-5). Mid-Year: each side has its own set per KPI. Files of the Tổng kết tab
(BR-47.2, CR-025) are the same with no KPI: kpi_code empty, a set of its own per side.

- Employee (PM-42): add / remove while his self rating is still a draft and the window is open; L1 or the person acting
  (PM-43): while his rating is a draft (BR-46.1, BR-46.2). A file belongs to its side, so only that side removes it.
- At most 5 files per KPI per side per phase, at most 5 MB each, only PDF, Word, Excel, PowerPoint, JPG, PNG; a wrong
  file is refused with the reason (BR-46.3).
- Whoever sees the rating of a side sees and downloads its files (BR-46.4, core/visibility.py).
- Year-End (INC-7) keeps its own set (phase YE) under the same rules, with the Year-End sides (services/yearend/sides.py)."""
import base64
import binascii

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core import actions, clock, visibility
from app.core.context import Actor
from app.core.errors import Forbidden, NotFound, RuleError
from app.data.feedback_tables import KpiAttachment
from app.data.goal_tables import GoalSheet
from app.services.goal import build
from app.services.midyear import my_actions
from app.services.midyear.sides import BY_NAME

TYPES = {'pdf': 'PDF', 'doc': 'Word', 'docx': 'Word', 'xls': 'Excel', 'xlsx': 'Excel', 'ppt': 'PowerPoint',
         'pptx': 'PowerPoint', 'jpg': 'JPG', 'jpeg': 'JPG', 'png': 'PNG'}
MAX_FILES, MAX_BYTES = 5, 5 * 1024 * 1024
PHASE = 'MY'


def side_of(name: str, phase: str = PHASE):
    """The Side of a file: Mid-Year here, Year-End from services/yearend (imported late: yearend builds on this package).
    A side that does not exist (yet: the Year-End L1 side comes with INC-7b) is refused with a reason, never a crash."""
    if phase == 'YE':
        from app.services.yearend.sides import BY_NAME as YE_SIDES
        s = YE_SIDES.get(name)
        if s is None:
            raise RuleError('VALIDATION', 'Year-End: chỉ nhân viên tải / xóa file ở phần tự đánh giá; phía L1 làm ở INC-7b')
        return s
    s = BY_NAME.get(name)
    if s is None:
        raise RuleError('VALIDATION', 'Bên tải file là Employee hoặc L1')
    return s


def of_sheet(db: Session, gs: GoalSheet, phase: str = PHASE) -> list[KpiAttachment]:
    q = (select(KpiAttachment).where(KpiAttachment.goal_sheet_id == gs.goal_sheet_id, KpiAttachment.phase == phase)
         .order_by(KpiAttachment.uploaded_at, KpiAttachment.attachment_id))
    return list(db.scalars(q))


def upload(db: Session, actor: Actor, gs: GoalSheet, kpi_code: str | None, side: str, file_name: str, content_b64: str,
           phase: str = PHASE) -> KpiAttachment:
    s = side_of(side, phase)
    actions.ensure(db, actor, s.file, gs, my_actions.relations(db, actor, gs))
    kpi_code = kpi_code or None
    if kpi_code is not None and kpi_code not in {x.kpi_code for x in build.lines(db, gs)}:
        raise RuleError('VALIDATION', f'{gs.goal_sheet_id} không có KPI {kpi_code}')
    where, key = (kpi_code or 'Tổng kết'), (kpi_code or 'summary')
    name = (file_name or '').strip()[:200]
    ext = name.rsplit('.', 1)[-1].lower() if '.' in name else ''
    if ext not in TYPES:
        raise RuleError('BR-46.3', f'{name or "File"}: chỉ nhận PDF, Word, Excel, PowerPoint, ảnh JPG / PNG', {key: 'Sai loại file'})
    try:
        data = base64.b64decode(content_b64 or '', validate=True)
    except (binascii.Error, ValueError):
        raise RuleError('VALIDATION', 'Nội dung file không đọc được') from None
    if len(data) > MAX_BYTES:
        raise RuleError('BR-46.3', f'{name}: file quá 5 MB', {key: 'File quá 5 MB'})
    if not data:
        raise RuleError('BR-46.3', f'{name}: file rỗng', {key: 'File rỗng'})
    count = db.scalar(select(func.count()).select_from(KpiAttachment).where(
        KpiAttachment.goal_sheet_id == gs.goal_sheet_id, KpiAttachment.kpi_code.is_(None) if kpi_code is None else KpiAttachment.kpi_code == kpi_code,
        KpiAttachment.phase == phase, KpiAttachment.side == side))
    if count >= MAX_FILES:
        raise RuleError('BR-46.3', f'{where} đã có {MAX_FILES} file của bên {side}: xóa bớt rồi tải tiếp', {key: 'Đã đủ 5 file'})
    row = KpiAttachment(goal_sheet_id=gs.goal_sheet_id, kpi_code=kpi_code, phase=phase, side=side, file_name=name,
                        file_type=TYPES[ext], file_size=len(data), uploaded_by=actor.emp_code, uploaded_at=clock.now(db),
                        content=data)
    db.add(row)
    db.flush()
    return row


def remove(db: Session, actor: Actor, gs: GoalSheet, row: KpiAttachment) -> None:
    actions.ensure(db, actor, side_of(row.side, row.phase).file, gs, my_actions.relations(db, actor, gs))
    db.delete(row)
    db.flush()


def readable(kind: str | None, gs: GoalSheet, row: KpiAttachment) -> bool:
    return kind is not None and visibility.can_see(kind, visibility.side_block(row.phase, row.side), gs)


def get(db: Session, aid: int) -> KpiAttachment:
    row = db.get(KpiAttachment, aid)
    if row is None:
        raise NotFound(f'Không có file {aid}')
    return row


def ensure_readable(kind: str | None, gs: GoalSheet, row: KpiAttachment) -> None:
    if not readable(kind, gs, row):
        raise Forbidden('PM-44', 'Bạn chưa được xem rating của bên này nên chưa tải được file (BR-46.4)')
