"""Files sent with a comment or a reply (BR-16.7, CR-026; the file rules are those of BR-46.3, attachments.py).

- At most 5 files a comment, at most 5 MB each, only PDF, Word, Excel, PowerPoint, JPG, PNG. Every file is checked before
  anything is stored: one wrong file refuses the whole comment (422, the file name and the reason), so a comment and its files
  are saved together or not at all.
- The files go with the comment and are never added to or removed from it afterwards.
- Whoever sees the comment sees and downloads its files (comments are read by every reader of the goal sheet, VIS-1).
- They are not the files of a KPI: they do not count for the 5 files a KPI takes (attachments.py)."""
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import clock
from app.core.context import Actor
from app.core.errors import Invalid, NotFound
from app.data.feedback_tables import CommentAttachment, Feedback
from app.data.goal_tables import GoalSheet
from app.services.midyear.attachments import MAX_BYTES, MAX_FILES, TYPES

MIME = {'pdf': 'application/pdf', 'doc': 'application/msword',
        'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'xls': 'application/vnd.ms-excel', 'xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        'ppt': 'application/vnd.ms-powerpoint',
        'pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
        'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'png': 'image/png'}
IMAGES = ('image/jpeg', 'image/png')


@dataclass(frozen=True)
class Upload:
    """A file as it came in the form: the name the person's computer gave and its bytes (at most MAX_BYTES + 1 read)."""
    name: str
    data: bytes


def is_image(row: CommentAttachment) -> bool:
    return row.mime_type in IMAGES


def _name(raw: str) -> str:
    return (raw or '').replace('\\', '/').rsplit('/', 1)[-1].strip()[:200]


def check(files: list[Upload]) -> list[tuple[str, str, bytes]]:
    """(name, mime type, bytes) of every file, in the order sent; raises when any file is wrong, naming each one."""
    problems = []
    if len(files) > MAX_FILES:
        problems.append(f'{_name(files[MAX_FILES].name) or "File"}: mỗi comment tối đa {MAX_FILES} file')
    ok = []
    for f in files[:MAX_FILES]:
        name = _name(f.name)
        ext = name.rsplit('.', 1)[-1].lower() if '.' in name else ''
        if ext not in TYPES:
            problems.append(f'{name or "File"}: chỉ nhận PDF, Word, Excel, PowerPoint, ảnh JPG / PNG')
        elif not f.data:
            problems.append(f'{name}: file rỗng')
        elif len(f.data) > MAX_BYTES:
            problems.append(f'{name}: file quá 5 MB')
        else:
            ok.append((name, MIME[ext], f.data))
    if problems:
        text = '; '.join(problems)
        raise Invalid('BR-16.7', text, {'files': text})
    return ok


def save(db: Session, actor: Actor, row: Feedback, files: list[tuple[str, str, bytes]]) -> None:
    now = clock.now(db)
    for name, mime, data in files:
        db.add(CommentAttachment(feedback_id=row.feedback_id, file_name=name, mime_type=mime, size_bytes=len(data),
                                 uploaded_by=actor.emp_code, uploaded_at=now, content=data))
    db.flush()


def of_sheet(db: Session, gs: GoalSheet) -> dict[int, list[CommentAttachment]]:
    """Files of every comment of the goal sheet, by comment id, in the order they were sent."""
    q = (select(CommentAttachment).join(Feedback, Feedback.feedback_id == CommentAttachment.feedback_id)
         .where(Feedback.goal_sheet_id == gs.goal_sheet_id, Feedback.phase == 'MY').order_by(CommentAttachment.id))
    out: dict[int, list[CommentAttachment]] = {}
    for a in db.scalars(q):
        out.setdefault(a.feedback_id, []).append(a)
    return out


def get(db: Session, attachment_id: int) -> CommentAttachment:
    row = db.get(CommentAttachment, attachment_id)
    if row is None:
        raise NotFound(f'Không có file {attachment_id}')
    return row
