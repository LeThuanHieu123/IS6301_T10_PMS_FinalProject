"""In-app notifications: bell + send log (BR-32.1, PM-39 'Gửi thông báo': System executes). No real e-mail.
Types, templates and schedules are configured in menu 8.4 from INC-2 (Notification Setting)."""
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core import clock
from app.data.system_tables import Notification


def send(db: Session, recipients: list[str], event_code: str, title: str, body: str = '', link: str | None = None) -> int:
    """Sent by the System. Recipients are employee codes; duplicates are sent once."""
    biz_date, biz_at = clock.today(db), clock.now(db)
    unique = list(dict.fromkeys(r for r in recipients if r))
    for emp in unique:
        db.add(Notification(recipient_emp=emp, event_code=event_code, title=title, body=body, link=link,
                            biz_date=biz_date, biz_at=biz_at))
    db.flush()
    return len(unique)


def inbox(db: Session, emp_code: str, limit: int = 50) -> list[Notification]:
    return list(db.scalars(select(Notification).where(Notification.recipient_emp == emp_code)
                           .order_by(Notification.biz_at.desc(), Notification.id.desc()).limit(limit)))


def mark_read(db: Session, emp_code: str, notification_id: int) -> bool:
    res = db.execute(update(Notification).where(Notification.id == notification_id, Notification.recipient_emp == emp_code,
                                                Notification.read_at.is_(None)).values(read_at=clock.real_now()))
    return res.rowcount > 0
