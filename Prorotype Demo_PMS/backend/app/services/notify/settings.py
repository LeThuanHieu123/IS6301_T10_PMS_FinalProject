"""Menu 8.4 Notification (PM-38): Corporate HR switches each type on / off, edits its content and reminder schedule;
every other role only reads (v21, CR-024).
Recipients are fixed by the BR of each type (catalog), shown read-only (brief INC-02, chỗ tự diễn giải)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import clock, stamps
from app.core.errors import NotFound, RuleError
from app.data.config_tables import NotificationSetting
from app.services.notify.catalog import BY_CODE, TYPES
from app.services.notify.send import VAR
from app.services.org.people import display_name

MAX_TEMPLATE = 1000      # Data_Dictionary Text(1000)
MIN_OFFSET, MAX_OFFSET = -30, 30   # reviewer G4.2 F9: a reminder stays near its due date


def row(db: Session, s: NotificationSetting) -> dict:
    t = BY_CODE[s.event_code]
    return {'event_code': s.event_code, 'title': t.title, 'group': t.group, 'stage': t.stage, 'when': t.when,
            'source': t.source, 'recipients': list(s.recipients), 'variables': list(t.variables), 'enabled': s.enabled == 'Y',
            'template': s.template, 'offset_days': list(s.offset_days) if s.offset_days is not None else None,
            'updated_by': display_name(db, s.updated_by), 'updated': stamps.out(db, s)['updated']}


def list_settings(db: Session) -> list[dict]:
    order = {t.code: i for i, t in enumerate(TYPES)}
    rows = sorted(db.scalars(select(NotificationSetting)), key=lambda s: order.get(s.event_code, 99))
    return [row(db, s) for s in rows]


def _check(event_code: str, template: str, offsets: list[int] | None) -> dict[str, str]:
    t = BY_CODE[event_code]
    errors = {}
    text = (template or '').strip()
    if not text:
        errors['template'] = 'Mẫu nội dung bắt buộc'
    elif len(text) > MAX_TEMPLATE:
        errors['template'] = f'Mẫu nội dung tối đa {MAX_TEMPLATE} ký tự'
    else:
        unknown = sorted({v for v in VAR.findall(text) if v not in t.variables})
        if unknown:
            errors['template'] = 'Biến không dùng được cho loại này: ' + ', '.join('{' + v + '}' for v in unknown)
    if t.group == 'event' and offsets:
        errors['offset_days'] = 'Loại thông báo theo sự kiện không có lịch nhắc'
    if t.group == 'reminder':                                                   # G4.2 F9
        if not offsets:
            errors['offset_days'] = 'Loại nhắc hạn cần ít nhất một ngày nhắc (muốn ngừng nhắc thì tắt loại này)'
        elif len(set(offsets)) != len(offsets):
            errors['offset_days'] = 'Lịch nhắc có ngày bị lặp'
        elif any(not MIN_OFFSET <= o <= MAX_OFFSET for o in offsets):
            errors['offset_days'] = f'Mỗi ngày nhắc nằm trong {MIN_OFFSET} đến +{MAX_OFFSET} ngày so với hạn'
    return errors


def update(db: Session, actor_emp: str, event_code: str, enabled: bool, template: str, offsets: list[int] | None) -> dict:
    s = db.get(NotificationSetting, event_code)
    if s is None or event_code not in BY_CODE:
        raise NotFound('Không có loại thông báo này')
    errors = _check(event_code, template, offsets)
    if errors:
        raise RuleError('DR-33', 'Chưa lưu được cấu hình thông báo: ' + '; '.join(errors.values()), errors)
    s.enabled = 'Y' if enabled else 'N'
    s.template = template.strip()
    if BY_CODE[event_code].group == 'reminder':
        s.offset_days = sorted(offsets or [])
    s.updated_by, s.updated_at = actor_emp, clock.now(db)
    db.flush()
    return row(db, s)
