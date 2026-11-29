"""In-app notifications of the signed-in user (BR-32.1)."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core import notifications
from app.core.auth import current_actor
from app.core.context import Actor
from app.data.db import get_db

router = APIRouter(prefix='/api')


class NotificationOut(BaseModel):
    id: int
    event_code: str
    title: str
    body: str
    link: str | None
    biz_date: str
    read: bool


@router.get('/notifications', response_model=list[NotificationOut])
def my_notifications(actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    return [NotificationOut(id=n.id, event_code=n.event_code, title=n.title, body=n.body, link=n.link,
                            biz_date=n.biz_date.isoformat(), read=n.read_at is not None)
            for n in notifications.inbox(db, actor.emp_code)]


@router.post('/notifications/{notification_id}/read')
def read_notification(notification_id: int, actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    return {'updated': notifications.mark_read(db, actor.emp_code, notification_id)}
